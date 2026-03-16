import requests
import json
import pandas as pd
import numpy as np
import logging
import datetime
import pytz
import click as ck

from home_messages_db import HomeMessagesDB


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Design command line interactions
CONTEXT_SETTINGS = dict(help_option_names=['-h', '--help'], ignore_unknown_options=True)
@ck.command(context_settings=CONTEXT_SETTINGS, no_args_is_help=True)
@ck.option('--hourly_att', prompt='the hourly attribute(s) of interest (see help for possible inputs), separated by comma (press enter if no attribute is needed)',
		      type=str, default='', required=False,
              help="The hourly attribute(s) to obtain, possible values: \n temperature_2m, relative_humidity_2m, apparent_temperature, precipitation, rain, snowfall, cloud_cover, wind_speed_10m, wind_direction_10m, soil_temperature_0_to_7cm, soil_moisture_0_to_7cm, etc. \n for complete set of attributes and their description, see https://open-meteo.com/en/docs/historical-weather-api")
@ck.option('--daily_att', prompt='the daily attribute(s) of interest (see help for possible inputs), separated by comma (press enter if no attribute is needed)', 
		      type=str, default='', required=False,
              help='The daily attribute(s) to obtain, possible values: \n temperature_2m_max, temperature_2m_min, precipitation_sum, rain_sum, snowfull_sum, precipitation_hours, sunrise, sunset, sunshine_duration, daylight_duration, wind_speed_10m_max, etc. \n for complete set of attributes and their description, see https://open-meteo.com/en/docs/historical-weather-api')
@ck.option('--start_date', prompt='enter start date (YYYY-MM-DD)', required=True,
              help='The start date of the period of interest, formatted as YYYY-MM-DD.')
@ck.option('--end_date', prompt='enter end date (YYYY-MM-DD)', required=True,
              help='The end date of the period of interest, formatted as YYYY-MM-DD.')
@ck.option('-d', '--dburl', prompt='SQLAlchemy database URL', required=True,
              help='The SQLAlchemy url of the database to insert the data in, example: "sqlite:///myhome.db".')


def openweathermap(hourly_att, daily_att, start_date, end_date, dburl):

	"""This tool downloads selected weather data from open-meteo api, and inserts it into the designated database through HomeMessagesDB class."""

	hourly_attribute = [x.strip().lower() for x in hourly_att.split(',')]
	daily_attribute = [x.strip().lower() for x in daily_att.split(',')]
	hourly_list = ['temperature_2m', 'relative_humidity_2m', 'dew_point_2m', 'apparent_temperature',
				'pressure_msl', 'surface_pressure', 'precipitation', 'rain', 'snowfall', 'cloud_cover',
				'cloud_cover_low', 'cloud_cover_mid', 'cloud_cover_high', 'shortwave_radiation',
				'direct_radiation', 'direct_normal_irradiance', 'diffuse_radiation', 'global_tilted_irradiance',
				'sunshine_duration', 'wind_speed_10m', 'wind_speed_100m', 'wind_direction_10m', 'wind_direction_100m',
				'wind_gusts_10m', 'et0_fao_evapotranspiration', 'weather_code', 'snow_depth', 'vapour_pressure_deficit',
				'soil_temperature_0_to_7cm', 'soil_temperature_7_to_28cm', 'soil_temperature_28_to_100cm',
				'soil_temperature_100_to_255cm', 'soil_moisture_0_to_7cm', 'soil_moisture_7_to_28cm', 'soil_moisture_28_to_100cm',
				'soil_moisture_100_to_255cm']
	daily_list = ['weather_code', 'temperature_2m_max', 'temperature_2m_min', 'apparent_temperature_max',
			   'apparent_temperature_min', 'precipitation_sum', 'rain_sum', 'snowfall_sum', 'precipitation_hours',
			   'sunrise', 'sunset', 'sunshine_duration', 'daylight_duration', 'wind_speed_10m_max',
			   'wind_gusts_10m_max', 'wind_direction_10m_dominant', 'shortwave_radiation_sum', 'et0_fao_evapotranspiration']

	# Verify attribute inputs
	if hourly_attribute != ['']:
		for a in hourly_attribute:
			if a not in hourly_list:
				raise ValueError(f'hourly attribute input {a} not available, see help for available attributes')
	
	if daily_attribute != ['']:
		for a in daily_attribute:
			if a not in daily_list:
				raise ValueError(f'daily attribute input {a} not available, see help for available attributes')
	
	# Check date inputs
	def validate(date_text):
		try:
			datetime.date.fromisoformat(date_text)
		except ValueError:
			raise ValueError("Incorrect data format, should be YYYY-MM-DD")
	validate(start_date)
	validate(end_date)

	start_datetime = datetime.datetime.strptime(start_date, '%Y-%m-%d').date()
	end_datetime = datetime.datetime.strptime(end_date, '%Y-%m-%d').date()
	if start_datetime > end_datetime:
		raise ValueError("End date must be no earlier than than start date")
	if start_datetime < datetime.date(1940, 1, 1) or start_datetime > datetime.date.today():
		raise ValueError(f"Start date is out of allowed range from 1940-01-01 to {datetime.date.today()}")
	if end_datetime > datetime.date.today():
		raise ValueError(f"End date is out of allowed range from 1940-01-01 to {datetime.date.today()}")
	
	# Get weather data from api 
	def request(url: str, params: any):
		session =  requests.Session()

		response = session.request("GET", url, params=params)
		if response.status_code in [400, 429]:
			response_body = response.json()
			raise KeyError(response_body)

		response.raise_for_status()
		session.close()
		data = response.content
		return json.loads(data.decode('utf-8'))

	url = "https://archive-api.open-meteo.com/v1/era5"
	params = {
		"latitude": 52.2433,
		"longitude": 4.4347,
		"start_date": start_date,
		"end_date": end_date,
		"hourly":  hourly_attribute,
		"daily": daily_attribute,
		"timezone": "Europe/Amsterdam"
	}
	response = request(url,params=params)
	
	db = HomeMessagesDB(dburl)

	# Show the number of entries already present in the database
	existing_count = db.get_message_count()
	logging.info(f"{existing_count} entries in database before insertion")

	# Specify time zone, as open meteo api does not support daylight saving time
	CEST = pytz.timezone("Etc/GMT-2")

	# Insert hourly data
	if hourly_att:
		hourly = response['hourly']
		hourly_units = response["hourly_units"]

		hourly['epoch'] = [int(datetime.datetime.strptime(t, '%Y-%m-%dT%H:%M').replace(tzinfo=datetime.timezone.utc).astimezone(CEST).timestamp()) for t in hourly['time']]
		del hourly["time"]

		hourly_dataframe = pd.DataFrame(data = hourly)
		hourly_dataframe_long = pd.melt(hourly_dataframe, id_vars="epoch", value_vars=hourly_attribute, var_name='attribute')
		hourly_dataframe_long["unit"] = [hourly_units[i] for i in hourly_dataframe_long['attribute']]
		hourly_dataframe_long["source"] = ['OpenWeatherMap_hourly'] * len(hourly_dataframe_long.index)

		db.insert_messages(hourly_dataframe_long.to_dict(orient='records'))

		# Print number of entries inserted
		hourly_count = db.get_message_count()
		logging.info(f"{hourly_count - existing_count} hourly weather entries inserted")

	# Insert daily data
	if daily_att:
		daily = response['daily']
		daily_units = response["daily_units"]

		daily['epoch'] = [int(datetime.datetime.strptime(t, '%Y-%m-%d').replace(tzinfo=datetime.timezone.utc).astimezone(CEST).timestamp()) for t in daily['time']]
		del daily["time"]

		daily_dataframe = pd.DataFrame(data = daily)
		daily_dataframe_long = pd.melt(daily_dataframe, id_vars="epoch", value_vars=daily_attribute, var_name='attribute')
		daily_dataframe_long["unit"] = [daily_units[i] for i in daily_dataframe_long['attribute']]
		daily_dataframe_long["source"] = ['OpenWeatherMap_daily'] * len(daily_dataframe_long.index)

		db.insert_messages(daily_dataframe_long.to_dict(orient='records'))

		# Print number of entries inserted
		daily_count = db.get_message_count()
		if hourly_att:
			logging.info(f"{daily_count - hourly_count} daily weather entries inserted")
		else:
			logging.info(f"{daily_count - existing_count} daily weather entries inserted")

	# Print total number of entries after insertion
	final_count = db.get_message_count()
	logging.info(f"{final_count} entries in database after insertion")

if __name__ == '__main__':
 	openweathermap()
