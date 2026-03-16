import glob  # Module for matching file paths with wildcard patterns
import gzip  # Module for handling compressed files
import os  # Module for interacting with the operating system

import click

from home_messages_db import HomeMessagesDB

CONTEXT_SETTINGS = dict(help_option_names=['-h', '--help'])


class CustomHelp(click.Command):
    def format_help(self, ctx, formatter):
        formatter.write_text("Usage:\n    smartthings.py [OPTIONS] smartthings202210.tsv.gz [...]\n")
        formatter.write_text(
            "Output options:\n    -d DBURL insert into the project database (DBURL is a SQLAlchemy database URL)\n")


@click.command(cls=CustomHelp, context_settings=CONTEXT_SETTINGS, no_args_is_help=True)
@click.argument('file_paths', type=click.Path(exists=True), nargs=-1)
@click.option('-d', '--dburl', required=True,
              help='DBURL insert into the project database (DBURL is a SQLAlchemy database URL)')
# Main function
def main(file_paths, dburl):
    db = HomeMessagesDB(dburl)

    # Show the number of entries already present in the database
    existing_count = db.get_message_count()
    print(f"Database currently has {existing_count} messages.")

    total_inserted = 0  # Initialize the total number of inserted messages

    # Expand file paths using glob.glob
    expanded_file_paths = []
    for file_pattern in file_paths:
        expanded_file_paths.extend(glob.glob(file_pattern))

    if not expanded_file_paths:
        print("No valid file paths provided. Exiting.")  # Print a message if no valid file paths were provided
        return

    files_processed = []
    for file_path in expanded_file_paths:
        if os.path.exists(file_path):
            print(f"Processing file: {file_path}")
            messages = load_data_from_file(file_path, dburl)
            if messages:
                db.insert_messages(messages)
                inserted_count = len(messages)
                total_inserted += inserted_count
                print(f"Loaded {inserted_count} messages from {file_path}")
            else:
                print(f"No valid messages loaded from {file_path}")  # Print a message if no valid messages were loaded
            files_processed.append(file_path)
        else:
            print(f"File {file_path} does not exist. Skipping...")  # Print a message if the file doesn't exist

    # Display the total number of entries in the database after insertion
    print(f"Total messages in database after insertion: {existing_count + total_inserted}")
    print("File processing completed.")


# Function to load data from a file
def load_data_from_file(file_path, dburl):
    db = HomeMessagesDB(dburl)
    messages = []
    open_func = gzip.open if file_path.endswith('.gz') else open  # Automatically handle compressed files

    try:
        with open_func(file_path, 'rt') as file:
            header = file.readline().strip().split('\t')
            if len(header) == 0:
                raise ValueError(f"File {file_path} has an invalid header.")

            for line in file:
                values = line.strip().split('\t')
                message = {}
                for i in range(len(header)):
                    if i < len(values):
                        message[header[i]] = values[i]
                    else:
                        message[header[i]] = ''  # Set missing values to an empty string

                message['source'] = 'smartthings'
                messages.append(message)

    except (ValueError, OSError) as e:
        print(f"Error reading file {file_path}: {e}")  # Print error message for invalid file or file format

    return messages


if __name__ == '__main__':
    main()
