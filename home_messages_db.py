from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime, func, distinct
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import logging
from datetime import datetime
from pytz import *
import pytz

Base = declarative_base()

# Base Message class representing a generic message
class Message(Base):
    __tablename__ = 'messages'
    id = Column(Integer, primary_key=True)
    source = Column(String, nullable=False)

    __mapper_args__ = {
        'polymorphic_identity': 'message',
        'polymorphic_on': source
    }

    def __init__(self, source):
        self.source = source

    def __repr__(self):
        return f"<Message(source='{self.source}')>"

# SmartThings Message subclass representing a message from SmartThings devices
class SmartThingsMessage(Message):
    __tablename__ = 'smartthings_messages'

    id = Column(Integer, ForeignKey('messages.id'), primary_key=True)
    loc = Column(String)
    level = Column(String)
    name = Column(String)
    epoch = Column(Integer, nullable=False)
    capability = Column(String)
    attribute = Column(String)
    value = Column(String)
    unit = Column(String)

    def __init__(self, loc=None, level=None, name=None, epoch=None, capability=None, attribute=None, value=None, unit=None, **kwargs):
        super().__init__(**kwargs)
        self.loc = loc
        self.level = level
        self.name = name
        self.epoch = epoch
        self.capability = capability
        self.attribute = attribute
        self.value = value
        self.unit = unit

    def __repr__(self):
        return f"<SmartThingsMessage(source='{self.source}', loc='{self.loc}', level='{self.level}', name='{self.name}', epoch={self.epoch}, capability='{self.capability}', attribute='{self.attribute}', value='{self.value}', unit='{self.unit}')>"

    __mapper_args__ = {
        'polymorphic_identity': 'smartthings',
        'inherit_condition': Message.id == id
    }

# P1e Message subclass representing a message about electricity usage
class P1eMessage(Message):
    __tablename__ = 'p1e_messages'
    
    id = Column(Integer, ForeignKey('messages.id'), primary_key=True)
    epoch = Column(Integer, nullable=False, primary_key=True)
    Electricity_imported_T1 = Column(Float)
    Electricity_imported_T2 = Column(Float)
    
    def __init__(self, epoch=None, Electricity_imported_T1=None, Electricity_imported_T2=None, **kwargs):
        super().__init__(**kwargs)
        self.epoch = epoch
        self.Electricity_imported_T1 = Electricity_imported_T1
        self.Electricity_imported_T2 = Electricity_imported_T2
        
    __mapper_args__ = {
        'polymorphic_identity': 'p1e',
        'inherit_condition': Message.id == id
    }

# P1g Message subclass representing a message about gas usage
class P1gMessage(Message):
    __tablename__ = 'p1g_messages'
    
    id = Column(Integer, ForeignKey('messages.id'), primary_key=True)
    epoch = Column(Integer, nullable=False, primary_key=True)
    Total_gas_used = Column(Float)
    
    def __init__(self, epoch=None, Total_gas_used=None, **kwargs):
        super().__init__(**kwargs)
        self.epoch = epoch
        self.Total_gas_used = Total_gas_used

    __mapper_args__ = {
        'polymorphic_identity': 'p1g',
        'inherit_condition': Message.id == id
    }

# OpenWeatherMap hourly Message subclass representing hourly weather data
class OpenWeatherMapMessage_hourly(Message):
    __tablename__ = 'OpenWeatherMap_hourly'
    
    id = Column(Integer, ForeignKey('messages.id'))
    epoch = Column(Integer, primary_key=True)
    attribute = Column(String, primary_key=True)
    value = Column(Float)
    unit = Column(String)

    def __init__(self, epoch=None, attribute=None, value=None, unit=None, **kwargs):
        super().__init__(**kwargs)
        self.epoch = epoch
        self.attribute = attribute
        self.value = value
        self.unit = unit

    __mapper_args__ = {
        'polymorphic_identity': 'OpenWeatherMap_hourly',
        'inherit_condition': Message.id == id
    }
    
# OpenWeatherMap daily Message subclass representing daily weather data
class OpenWeatherMapMessage_daily(Message):
    __tablename__ = 'OpenWeatherMap_daily'
    
    id = Column(Integer, ForeignKey('messages.id'), primary_key=True)
    epoch = Column(Integer, primary_key=True)
    attribute = Column(String, primary_key=True)
    value = Column(Float)
    unit = Column(String)
    
    def __init__(self, epoch=None, attribute=None, value=None, unit=None, **kwargs):
        super().__init__(**kwargs)
        self.epoch = epoch
        self.attribute = attribute
        self.value = value
        self.unit = unit

    __mapper_args__ = {
        'polymorphic_identity': 'OpenWeatherMap_daily',
        'inherit_condition': Message.id == id
    }
    
# HomeMessagesDB class for managing database operations
class HomeMessagesDB:
    def __init__(self, db_url):
        # Create database engine and tables
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    # Get the total count of messages in the database
    def get_message_count(self):
        with self.Session() as session:
            count = session.query(Message).count()
        return count

    # Get a message by its unique key
    def get_message_by_unique_key(self, session, unique_key):
        epoch, source, *rest = unique_key
        subclass = self.get_message_subclass(source)

        if subclass:
            query = session.query(subclass).filter(subclass.epoch == epoch)
            for attr, value in zip(self.get_unique_key_attrs(subclass), rest):
                query = query.filter(getattr(subclass, attr) == value)
            return query.first()
        else:
            return None
        
    # Insert a list of messages into the database
    def insert_messages(self, messages):
        with self.Session() as session:
            for msg in messages:
                message = self.create_message(msg)
                if message:
                    unique_key = self.get_unique_key(message)
                    existing_message = self.get_message_by_unique_key(session, unique_key)
                    if not existing_message:
                        session.add(message)

            session.commit()

    # Create a Message object based on the source type
    def create_message(self, msg):
        source = msg['source']

        if source == 'smartthings':
            return SmartThingsMessage(
                source=source,
                loc=msg.get('loc', ''),
                level=msg.get('level', ''),
                name=msg.get('name', ''),
                epoch=int(msg.get('epoch', 0)),
                capability=msg.get('capability', ''),
                attribute=msg.get('attribute', ''),
                value=msg.get('value', ''),
                unit=msg.get('unit', '')
            )
        elif source == 'p1e':
            return P1eMessage(
                source=source,
                epoch=msg.get('epoch', ''),
                Electricity_imported_T1 = msg.get('Electricity imported T1', ''),
                Electricity_imported_T2 = msg.get('Electricity imported T2', '')  
            )
        elif source == 'p1g':
            return P1gMessage(
                source=source,
                epoch=msg.get('epoch', ''),
                Total_gas_used = msg.get('Total gas used', '')
            )
        elif source == 'OpenWeatherMap_hourly':
            return OpenWeatherMapMessage_hourly(
                source="OpenWeatherMap_hourly",
                epoch=msg.get('epoch', ''),
                attribute=msg.get('attribute', ''),
                value=msg.get('value', ''),
                unit=msg.get('unit', '')
            )
        elif source == 'OpenWeatherMap_daily':
            return OpenWeatherMapMessage_daily(
                source="OpenWeatherMap_daily",
                epoch=msg.get('epoch', ''),
                attribute=msg.get('attribute', ''),
                value=msg.get('value', ''),
                unit=msg.get('unit', '')
            )
        else:
            return None

    # Generate a unique key for a message based on its type and attributes
    def get_unique_key(self, message):
        unique_key_attrs = {
            SmartThingsMessage: ('epoch', 'source', 'loc', 'level', 'capability', 'attribute', 'value', 'unit'),
            P1eMessage: ('epoch', 'source', 'Electricity_imported_T1', 'Electricity_imported_T2'),
            P1gMessage: ('epoch', 'source', 'Total_gas_used'),
            OpenWeatherMapMessage_hourly: ('epoch', 'source', 'attribute', 'value', 'unit'),
            OpenWeatherMapMessage_daily: ('epoch', 'source', 'attribute', 'value', 'unit'),
        }
        for cls, attrs in unique_key_attrs.items():
            if isinstance(message, cls):
                return tuple(getattr(message, attr) for attr in attrs)
        return None

    # Get a message by its unique key
    def get_message_by_unique_key(self, session, unique_key):
        epoch, source, *rest = unique_key
        subclass = self.get_message_subclass(source)

        if subclass:
            query = session.query(subclass).filter(subclass.epoch == epoch)
            for attr, value in zip(self.get_unique_key_attrs(subclass), rest):
                query = query.filter(getattr(subclass, attr) == value)
            return query.first()
        else:
            return None
       

    # Get the unique key attributes for a specific message subclass
    def get_unique_key_attrs(self, subclass):
        return {
            SmartThingsMessage: ('loc', 'level', 'capability', 'attribute', 'value', 'unit'),
            P1eMessage: ('Electricity_imported_T1', 'Electricity_imported_T2'),
            P1gMessage: ('Total_gas_used',),
            OpenWeatherMapMessage_hourly: ('attribute', 'value', 'unit'),
            OpenWeatherMapMessage_daily: ('attribute', 'value', 'unit'),
        }.get(subclass, ())
                

    # Query messages based on the provided filters
    def apply_filters(self, query, model, kwargs):
        for key, value in kwargs.items():
            if key == 'source':
                continue
            if hasattr(model, key):
                if key == 'start_time':
                    query = query.filter(model.epoch >= value.timestamp())
                elif key == 'end_time':
                    query = query.filter(model.epoch <= value.timestamp())
                else:
                    query = query.filter(getattr(model, key) == value)
        return query

    def query_messages(self, **kwargs):
        with self.Session() as session:
            source = kwargs.get('source')
            subclass = self.get_message_subclass(source)

            if subclass:
                query = session.query(subclass)
                query = self.apply_filters(query, subclass, kwargs)
            else:
                query = session.query(Message)
                query = self.apply_filters(query, Message, kwargs)

            results = query.all()
            return results[:kwargs.get('limit', None)]
        
    # Get the message subclass based on the source type
    def get_message_subclass(self, source):
        return {
            'smartthings': SmartThingsMessage,
            'p1e': P1eMessage,
            'p1g': P1gMessage,
            'OpenWeatherMap_hourly': OpenWeatherMapMessage_hourly,
            'OpenWeatherMap_daily': OpenWeatherMapMessage_daily,
        }.get(source)