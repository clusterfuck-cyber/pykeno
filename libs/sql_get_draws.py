import mysql.connector
import numpy as np
from datetime import datetime
config = {
    'user': 'keno',
    'password': 'V7^aq30$u%Z$',
    'host': '192.168.1.90',
    'database': 'keno'
}


def get_draws_d(num_rows=100, in_the_past=0, without_date=False):

    # Establish a database connection
    conn = mysql.connector.connect(**config)
    cursor = conn.cursor()

    sql = f"""
    WITH FirstRows AS (
        SELECT date_de_tirage, heure_de_tirage, boule1, boule2, boule3, boule4, boule5, boule6, boule7, boule8, boule9, boule10, boule11, boule12, boule13, boule14, boule15, boule16, boule17, boule18, boule19, boule20, multiplicateur
        FROM csvfdj 
        ORDER BY date_de_tirage DESC, heure_de_tirage DESC 
        LIMIT {in_the_past}, {num_rows + in_the_past}
    ) 
    SELECT date_de_tirage, heure_de_tirage, boule1, boule2, boule3, boule4, boule5, boule6, boule7, boule8, boule9, boule10, boule11, boule12, boule13, boule14, boule15, boule16, boule17, boule18, boule19, boule20, multiplicateur
    FROM FirstRows 
    ORDER BY date_de_tirage ASC, heure_de_tirage ASC;
    """

    cursor.execute(sql)
    data = tuple(cursor.fetchall())

    if without_date:
        data = np.array(data)
        return tuple(data[:, 2:])

    return data

def get_draws(num_rows = 28, in_the_past = 0, without_date = False):
    # Database connection parameters


    # Establish a database connection
    conn = mysql.connector.connect(**config)
    #print("Connection successful")

    # Create a cursor object
    cursor = conn.cursor()

    sql=f"""
    WITH FirstRows AS (
        SELECT date_de_tirage, heure_de_tirage, boule1, boule2, boule3, boule4, boule5, boule6, boule7, boule8, boule9, boule10, boule11, boule12, boule13, boule14, boule15, boule16, boule17, boule18, boule19, boule20 
        FROM csvfdj 
        ORDER BY date_de_tirage DESC, heure_de_tirage DESC 
        LIMIT {in_the_past}, {num_rows+in_the_past}
    ) 
    SELECT date_de_tirage, heure_de_tirage, boule1, boule2, boule3, boule4, boule5, boule6, boule7, boule8, boule9, boule10, boule11, boule12, boule13, boule14, boule15, boule16, boule17, boule18, boule19, boule20 
    FROM FirstRows 
    ORDER BY date_de_tirage ASC, heure_de_tirage ASC;
    """

    # SQL query to select data
    cursor.execute(sql)

    data=tuple(cursor.fetchall())

    if (without_date == True):
        data = np.array(data)
        return tuple(data[:, 2:])

    #print(f"Date du dernier tirage : {data[-1][0]} {data[-1][1]}")

    # Fetch and return the results
    return data
def get_draws_multi(num_rows = 28, in_the_past = 0, without_date = False, date_converted=False):
    # Database connection parameters

    # Establish a database connection
    conn = mysql.connector.connect(**config)
    #print("Connection successful")

    # Create a cursor object
    cursor = conn.cursor()

    sql=f"""
    WITH FirstRows AS (
        SELECT date_de_tirage, heure_de_tirage, boule1, boule2, boule3, boule4, boule5, boule6, boule7, boule8, boule9, boule10, boule11, boule12, boule13, boule14, boule15, boule16, boule17, boule18, boule19, boule20, multiplicateur
        FROM csvfdj 
        ORDER BY date_de_tirage DESC, heure_de_tirage DESC 
        LIMIT {in_the_past}, {num_rows+in_the_past}
    ) 
    SELECT date_de_tirage, heure_de_tirage, boule1, boule2, boule3, boule4, boule5, boule6, boule7, boule8, boule9, boule10, boule11, boule12, boule13, boule14, boule15, boule16, boule17, boule18, boule19, boule20, multiplicateur
    FROM FirstRows 
    ORDER BY date_de_tirage ASC, heure_de_tirage ASC;
    """

    # In derniers_tirages function
    sql += f""" 
        boule1, boule2, boule3, boule4, boule5, boule6, boule7, boule8, boule9, boule10, boule11, boule12, boule13, boule14, boule15, boule16, boule17, boule18, boule19, boule20, multiplicateur
    """


    # SQL query to select data
    cursor.execute(sql)

    data=tuple(cursor.fetchall())

    if (without_date == True):
        data = np.array(data)
        return tuple(data[:, 2:])

    #print(f"Date du dernier tirage : {data[-1][0]} {data[-1][1]}")

    # Fetch and return the results
    return data




    
def derniers_tirages(nombre_tirages, offset = 0, without_date = False, with_mult = False):
    
    # Database connection parameters

    # Establish a database connection
    conn = mysql.connector.connect(**config)
    #print("Connection successful")

    # Create a cursor object
    cursor = conn.cursor()

    # Construct the SQL query
    sql = f"""
    SELECT"""
    if not without_date:
        sql += """
        CASE 
            WHEN `heure_de_tirage` = 'midi' THEN CONCAT(`date_de_tirage`, ' 12:00:00')
            WHEN `heure_de_tirage` = 'soir' THEN CONCAT(`date_de_tirage`, ' 20:00:00')
        END AS `datetime_tirage`, """
    sql += f"""boule1, boule2, boule3, boule4, boule5, boule6, boule7, boule8, boule9, boule10, boule11, boule12, boule13, boule14, boule15, boule16, boule17, boule18, boule19, boule20 """
    if with_mult:
        sql += f""", multiplicateur """
    sql += f""" 
        FROM CsvFdj 
        ORDER BY date_de_tirage DESC, heure_de_tirage DESC 
        LIMIT {offset}, {nombre_tirages + offset}
    """

    # Execute the SQL query
    cursor.execute(sql)

    # Fetch all the data
    data = cursor.fetchall()

    # Create a list to hold modified data
    modified_data = []

    # Iterate over data and replace the first string column with datetime object
    for row in data:
        date_string = row[0]  # The first column (string)
        date_format = "%Y-%m-%d %H:%M:%S"  # Define the format of the string
        datetime_object = datetime.strptime(date_string, date_format)  # Create the datetime object
        # Replace the first element in the row with the datetime object and keep the rest of the row unchanged
        modified_row = (datetime_object, *row[1:])
        # Add the modified row to the new data list
        modified_data.append(modified_row)

    modified_data=tuple(modified_data[::-1])

    print(f"Dernier tirage : {modified_data[-1][0]}")

    # Fetch and return the results
    return modified_data

