import click
import gzip
import logging
from datetime import datetime
import pandas as pd
from home_messages_db import HomeMessagesDB
import pytz

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

CONTEXT_SETTINGS = dict(help_option_names=['-h', '--help'])

class CustomHelp(click.Command):
    def format_help(self, ctx, formatter):
        formatter.write_text("Usage:\n    p1e.py [OPTIONS] P1e-2022-12-01-2023-01-10.csv.gz [...]\n")
        formatter.write_text("Output options:\n    -d DBURL insert into the project database (DBURL is a SQLAlchemy database URL)\n")

@click.command(cls=CustomHelp, context_settings=CONTEXT_SETTINGS, no_args_is_help=True)
@click.argument('files', type=click.Path(exists=True), nargs=-1)
@click.option('-d','--dburl', required=True, help='DBURL insert into the project database (DBURL is a SQLAlchemy database URL)')
def insert_electricity_data(files, dburl):
    """
    This tool inserts electricity consumption data from P1e files into the database.
    """
    db = HomeMessagesDB(dburl)
    
    # Show the number of entries already present in the database
    existing_count = db.get_message_count()
    logging.info(f"{existing_count} entries in database before insertion")

    all_data = pd.DataFrame()
    
    for file in files:
        logging.info(f"Processing file: {file}")
        try:
            df = load_data_from_file(file)
            all_data = pd.concat([all_data, df])
        except Exception as e:
            logging.error(f"Failed to process file {file}: {e}")

    if not all_data.empty:
        all_data.dropna(subset=['Electricity imported T1', 'Electricity imported T2'], inplace=True)
        all_data.drop_duplicates(subset=['epoch'], inplace=True)
        all_data["source"] = ["p1e"] * len(all_data.index)
        records = all_data.to_dict(orient='records')
        db.insert_messages(records)
        logging.info(f"{len(records)} entries inserted")
    else:
        logging.warning("No valid data to insert")

    final_count = db.get_message_count()
    logging.info(f"{final_count - existing_count} entries inserted")
    logging.info(f"{final_count} entries in database after insertion")

def load_data_from_file(file_path):
    """
    Loads data from a given file path, handles compressed files if necessary,
    and returns a DataFrame.
    """
    open_func = gzip.open if file_path.endswith('.gz') else open

    with open_func(file_path, 'rt') as f:
        #df = pd.read_csv(f, usecols=['time', 'Electricity imported T1', 'Electricity imported T2', 'Import T1 kWh', 'Import T2 kWh'])
        df = pd.read_csv(f)

    # Check for the column names and rename if necessary
    if 'Electricity imported T1' in df.columns and 'Electricity imported T2' in df.columns:
        df = df[['time', 'Electricity imported T1', 'Electricity imported T2']]
        df.columns = ['epoch', 'Electricity imported T1', 'Electricity imported T2']
        df["epoch"] = df['epoch'].apply(convert_to_timestamp)
    elif 'Import T1 kWh' in df.columns and 'Import T2 kWh' in df.columns:
        df = df[['time', 'Import T1 kWh', 'Import T2 kWh']]
        df.columns = ['epoch', 'Electricity imported T1', 'Electricity imported T2']
        df["epoch"] = df['epoch'].apply(convert_to_timestamp)
    else:
        raise ValueError("Required columns not found in the file.")
    
    return df


def convert_to_timestamp(time_str):
    """
    Converts a time string to a Unix timestamp.
    """
    dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M")
    localized_dt = pytz.timezone('Europe/Amsterdam').localize(dt)
    return int(localized_dt.timestamp())

if __name__ == '__main__':
    insert_electricity_data()