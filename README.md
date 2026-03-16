# EfDS-Group-Assignment

## Project Background and Objectives

This README file provides detailed usage instructions for several command-line tools designed to insert data from various sources into a SQLAlchemy-compatible database. The tools included are `smartthings.py`, `p1e.py`, `p1g.py`, and `openweathermap.py`. Each tool is specifically designed to handle a different type of data source, ensuring efficient integration and data management. These tools automatically handle compressed files, display the count of existing entries in the database, and support wildcard file paths.

The broader aim of this project is to analyze and optimize home energy consumption by integrating and examining data from various smart home devices and weather conditions. We aim to:

1. **Identify Usage Patterns**: Understand daily, weekly, and seasonal patterns in energy and gas usage.
2. **Identify Correlation**: Examine the relationship between energy consumption and external factors such as weather conditions.
3. **Anomaly Detection**: Detect and investigate anomalies in device performance and energy usage, thus identifying potential areas for energy savings and efficiency improvements.

## Database Schema

![alt text](https://github.com/Desperado991128/GA2024_6/blob/main/images/Database%20schema%20final.PNG)

## General Workflow

![alt text](https://github.com/Desperado991128/GA2024_6/blob/main/images/DS-project-workflow.png)

## Example Usage of smartthings.py
### martthings tool
The `smartthings.py` tool is designed to insert data from SmartThings files into the database. Here's how to use the tool:  

### usage
- smartthings.py [OPTIONS] smartthings202210.tsv.gz [...]  

### options
- `-d`, `--dburl` (required): Specify the SQLAlchemy database URL for inserting data into the project database.
- `-h`, `--help`: Show the help message and exit.

### example
To load data from a single file `smartthings/smartthings.202403.tsv.gz` into the database `myhome.db`:  

- smartthings.py -d sqlite:///myhome.db smartthings/smartthings.202403.tsv.gz  

To load data from multiple files matching the pattern `smartthings/smartthings.*` into the database `myhome.db`:  

- smartthings.py -d sqlite:///myhome.db smartthings/smartthings.*  

### additional features
- Automatic handling of compressed files
- Display the count of existing entries in the database
- Display the total count of entries in the database after insertion
- Support for wildcard file paths
- Handling missing column values

## Example Usage of p1e.py
### p1e tool
The `p1e.py` tool is designed to insert data from p1e files into the database. Here's how to use the tool: 

### usage

- p1e.py [OPTIONS] P1e-2022-12-01-2023-01-10.csv.gz [...]

### options
- `-d`, `--dburl` (required): Specify the SQLAlchemy database URL for inserting data into the project database.
- `-h`, `--help`: Show the help message and exit.

### example
To load data from multiple files matching the pattern `P1e/P1e-.*` into the database `myhome.db`:  

- python p1e.py -d sqlite:///myhome.db P1e/P1e-*.csv.gz

### additional features
- Automatic handling of compressed files 
- Display the count of existing entries in the database 
- Support for wildcard file paths 
- Handling missing column values 
- Converts a time string to a Unix timestamp 

## Example Usage of p1g.py
### p1g tool
The `p1g.py` tool is designed to insert data from p1g files into the database. Here's how to use the tool: 

### usage

- p1g.py [OPTIONS] P1g-2022-12-01-2023-01-10.csv.gz [...]

### options
- `-d`, `--dburl` (required): Specify the SQLAlchemy database URL for inserting data into the project database.
- `-h`, `--help`: Show the help message and exit.

### example
To load data from multiple files matching the pattern `P1g/P1g-.*` into the database `myhome.db`:  

- python p1g.py -d sqlite:///myhome.db P1g/P1g-*.csv.gz

### additional features
- Automatic handling of compressed files 
- Display the count of existing entries in the database 
- Support for wildcard file paths 
- Handling missing column values 
- Converts a time string to a Unix timestamp 

## Example Usage of openwheathermap.py
### openweathermap tool 
The `openweathermap.py` tool is designed to insert data from open meteo api. Here's how to use the tool: 

### usage
- python openweathermap.py [OPTIONS]

### options
- `--hourly_att` (optional): Specify the hourly attribute(s) of interest for the inserted data.
- `--daily_att` (optional): Specify the daily attribute(s) of interest for the inserted data.
- `--start_date` (required): Specify the start date of time range of interest for the inserted data.
- `--hourly_att` (required): Specify the end date of time range of interest for the inserted data; should be no later than the start date.
- `-d`,`--dburl` (required): Specify the SQLAlchemy database URL for inserting data into the project database.
- `-h`, `--help`: Show the help message and exit.

### example
To load hourly temperature and precipitaion data and daily maximum temperature data from 2023-01-01 to 2023-01-31 from open meteo api into the database `myhome.db`, according to the inputs: 

- openweathermap.py --hourly_att temperature_2m,precipitation --daily_att temperature_2m_max --start_date 2023-01-01 --end_date 2023-01-31 --dburl sqlite:///myhome.db 

### additional features
- Get data from API
- Automatic retrieve data on demand (automatic space removal and case-insensitive)
- Display the count of existing entries in the database 
- Display the count of hourly/daily attribute entries inserted
- Display the total count of entries in the database after insertion
- Informative error message for invalid input

## Data Analysis Reports

The data analysis part of this project contains three files: `report_energy_gas_usage.ipynb`, `report_electricity_usage.ipynb`, and `report_home_activity_detection.ipynb`.

### 1. `report_energy_gas_usage.ipynb`
This Jupyter notebook conducts an analysis on the interplay between energy and gas usage and outside temperature. It aims to address two main questions:
1. What is the distribution of energy and gas usage over a day?
2. Does gas usage depend on the outside temperature?

#### Contents
- **Introduction**: Provides an overview of the importance of understanding energy and gas consumption patterns.
- **Data Sources and Preparation**: Details on data retrieval and processing using scripts `p1e.py`, `p1g.py`, and `openweathermap.py` for electricity, gas, and weather data respectively.
- **Analysis Outline**:  Describes the methods and visualizations used to analyze the data, including line plots, correlation analysis, and regression models.

### 2. `report_home_activity_detection.ipynb`
The "Home Activity Detection" report analyzes the data from motion sensors, door sensors, and power meters to identify time intervals when no one is at home. The report provides a visual representation of the no one home durations for each day in March 2024, along with a statistical comparison between weekends and weekdays.

#### Contents

- **Introduction**: Provides a visual representation of the no one home durations for each day in March 2024, along with a statistical comparison between weekends and weekdays.
- **Data Sources and Preparation**: Details on data retrieval and processing using scripts `smartthings.py` for motion sensors, door sensors, and power meters.
- **Analysis Outline**: Describes the methods and visualizations used to analyze the data, including statistical comparison, tables and boxplots.


### 3. `report_electricity_usage.ipynb`

The "Weather's influence on home electricity usage" report inspect the influence of different weather attributes on daily electricity usage, including temperature, precipitation, daylight duration, sunlight duration, and windspeed, as well as different patterns on weekdays and weekends. We build a linear regression model and a GAM model on energy usage over one year, and take a deeper look at how different weather attributes affect energy usage.

#### Contents
- **Introduction**: Provides an overview of the factors effect on daily home electricity usage, and finds significant difference between electricity usage of weekdays and weekends.
- **Data Sources and Preparation**: The `HomeMessagesDB` class, gets the p1e and openweathermap data of interest, converts the variables into desired type and scale, and finally forms a wide format dataframe for following analysis.
- **Analysis Outline**: Describes methods and visualizations used to analyze the data, including line plots, violin plots, and regression models.

## Contribution & Task Distribution

All members contribute equally to this project, the information for each member is given below:

- Xuqiang Zhan: s3804437, GitHub ID **joezhan94**
- Jia Song: s3952932, GitHub ID **jiaaa97**
- Peiwen Yin: s3903001, GitHub ID **pp12123**
- Weimin Wang: s4080750, GitHub ID **crazywilliam**
- Qingyu Meng: s2801132, GitHub ID **Desperado991128**
- Qianqian Bai: s4177495, GitHub ID **Qianqian19970711**

The task distribution for each part is described here:

- Project & repository page set-up: Qingyu Meng
- Database schema design: Jia Song, Xuqiang Zhan
- Database access module (home_message_db.py): Qianqian Bai, Peiwen Yin, Weimin Wang
- Command line tools (smartthings.py): Peiwen Yin, Weimin Wang
- Command line tools (p1e.py and p1g.py): Qingyu Meng, Qianqian Bai
- Command line tools (openweathermap.py): Jia Song, Xuqiang Zhan
- Data analysis (report_home_activity_detection.ipynb): Peiwen Yin, Weimin Wang
- Data analysis (report_electricity_usage.ipynb): Jiasong, Xuqiang Zhan
- Data analysis (report_energy_gas_usage.ipynb): Qianqian Bai, Qingyu Meng
- Code and format standardization/integration: Jia Song, Xuqiang Zhan
- Testing & integration: Qianqian Bai, Weimin Wang
- **README** section: Qingyu Meng, Peiwen Yin
