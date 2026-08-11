import csv
import sys
import time
from common import *


def convert_bell_csv(input_path, output_path, mappings):
    """
    Read a BELL CSV file and write a QIF file.

    Args:
        input_path:  Path to the input CSV file.
        output_path: Path for the output QIF file.
        mappings:    Dict mapping source fund names to destination fund names.

    Returns:
        The number of transactions written.
    """
    transactions_written = 0

    with open(input_path, newline='\n') as csvfile:
        reader = csv.DictReader(csvfile)

        with open(output_path, 'w') as outputfile:
            # Write the header
            outputfile.write('!Type:Invst\n')

            for row in reader:
                # Normalize column keys and values by stripping whitespace
                row = {k.strip(): v.strip() if isinstance(v, str) else v for k, v in row.items()}

                # Fund Name needs to be in the mappings
                if row['Fund Name'] in mappings:
                    date = format_bell_date(row['Transaction Date'])
                    fundname = mappings[row['Fund Name']]
                    units = row['Shares Purchased/Sold']
                    amount = strip_currency(row['Dollars'])
                    price = strip_currency(row['Price'])

                    if row['Type'] == 'Contributions':
                        action = 'Buy'
                        transaction = (
                            f"{date}\nN{action}\nY{fundname}\nI{price}\nQ{units}\nU{amount}\nT{amount}\n^\n"
                        )
                        outputfile.write(transaction)
                        transactions_written += 1

                    elif row['Type'] == 'Earnings':
                        action = 'ReinvDiv'
                        transaction = (
                            f"{date}\nN{action}\nY{fundname}\nI{price}\nQ{units}\nU{amount}\nT{amount}\n^\n"
                        )
                        outputfile.write(transaction)
                        transactions_written += 1

                    elif row['Type'] == 'Dividend':
                        action = 'ReinvDiv'
                        transaction = (
                            f"{date}\nN{action}\nY{fundname}\nI{price}\nQ{units}\nU{amount}\nT{amount}\n^\n"
                        )
                        outputfile.write(transaction)
                        transactions_written += 1

                    elif row['Type'] == 'Third Party Fee':
                        action = 'Sell'
                        transaction = (
                            f"{date}\nN{action}\nY{fundname}\nI{price}\nQ{units.replace('-', '')}\nO{amount.replace('-', '')}\n^\n"
                        )
                        outputfile.write(transaction)
                        transactions_written += 1

                    elif row['Type'] == 'Recordkeeping Fee':
                        action = 'Sell'
                        transaction = (
                            f"{date}\nN{action}\nY{fundname}\nI{price}\nQ{units.replace('-', '')}\nO{amount.replace('-', '')}\n^\n"
                        )
                        outputfile.write(transaction)
                        transactions_written += 1

                    else:
                        print(f'Unhandled Type: {row["Type"]}')

                elif row['Fund Name'] != 'Cash':
                    print(f'Fund Name not found in mappings: {row["Fund Name"]}')

    return transactions_written


# --------------------------------------------
# Main program starts here

if __name__ == '__main__':
    # Check if the filename was provided
    if len(sys.argv) == 1:
        print("Filename was not provided!")
        exit()

    print('Get the filename to import')
    filename = sys.argv[1]

    # Load the mappings for BELL
    mappings = load_mappings('BELL')

    input_path = 'input/' + filename
    output_path = 'output/' + str(int(time.time())) + '-BELL.QIF'

    convert_bell_csv(input_path, output_path, mappings)
    print('Done')
