#import matplotlib.pyplot as plt
#from mpl_toolkits.mplot3d import Axes3D
import platform

import os
import datetime
#from io import BytesIO
import subprocess
import platform
import numpy as np
import base64
import datetime

# All possible ball values (assuming balls are numbered from 1 to 10)
all_ball_values = range(1, 71)

exec_start = datetime.datetime.now()

from datetime import datetime, timedelta

def predicted_draw_date_time(date_de_tirage, heure_de_tirage):

    if (next(iter(heure_de_tirage))=="midi"):
        last_draw_datetime = datetime.strptime(f"{date_de_tirage} 13:00:00", "%Y-%m-%d %H:%M:%S")
    elif (next(iter(heure_de_tirage))=="soir"):
        last_draw_datetime = datetime.strptime(f"{date_de_tirage} 20:00:00", "%Y-%m-%d %H:%M:%S")
    else:
        raise ValueError("heure_de_tirage non valide.")

    """
    Calculate the predicted draw date and time based on the last draw datetime.
    
    Args:
    - last_draw_datetime (datetime): The datetime of the last draw.
    
    Returns:
    - datetime: The predicted draw datetime.
    """
    # Check the hour of the last draw to determine the next draw time
    if last_draw_datetime.hour == 20:  # 'soir' corresponds to 20:00
        # If the last draw was in the evening, the next draw is the next day at noon
        predicted_draw_datetime = last_draw_datetime + timedelta(days=1)
        predicted_draw_datetime = predicted_draw_datetime.replace(hour=13, minute=0, second=0)
    elif last_draw_datetime.hour == 13:  # 'midi' corresponds to 12:00
        # If the last draw was at noon, the next draw is the same day in the evening
        predicted_draw_datetime = last_draw_datetime.replace(hour=20, minute=0, second=0)
    else:
        raise ValueError("Invalid last_draw_datetime. Expected hour to be 13 or 20.")
    
    return predicted_draw_datetime

def open_document(file_path):
    try:
        if platform.system() == 'Windows':
            os.startfile(file_path)
        elif platform.system() == 'Darwin':  # macOS
            subprocess.run(['open', file_path])
        else:  # Linux and other Unix-like systems
            subprocess.run(['xdg-open', file_path])
    except Exception as e:
        print(f"An error occurred: {e}")

def script_name(): return os.path.basename(__file__)
def exec_start(): return exec_start
def file_name(start): return f"{start.strftime('%Y%m%d-%H%M%S')}-{script_name()}"

def list_to_french_string(numbers):
    if not numbers:
        return ""
    if len(numbers) == 1:
        return str(numbers[0])
    if len(numbers) == 2:
        return f"{numbers[0]} et {numbers[1]}"
    
    # For lists with more than two elements
    return ", ".join(map(str, numbers[:-1])) + f", et {numbers[-1]}"

def save_plot_to_base64(fig):
    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=72, pil_kwargs={"quality": 50})
    buf.seek(0)
    string = base64.b64encode(buf.read())
   
def create_plot_from_comb(combination, probability, title, index):
    """
    Projects a list of numbers onto a sphere using spherical coordinates.
    """
    # Normalize numbers to the range [0, 1]
    normalized_numbers = np.array(combination) / 70

    radius = np.mean(normalized_numbers)
    
    # Calculate angles for spherical coordinates
    phi = normalized_numbers * np.pi  # Scale to [0, π]
    """   np.linspace(0, np.pi, MAX_COMBINATION_SIZE)
    """

    theta = normalized_numbers * 2 * np.pi  # Scale to [0, 2π]
    
    phi = np.array(phi)
    theta = np.array(theta)

    # Convert spherical coordinates to Cartesian coordinates
    x = radius * np.sin(phi) * np.cos(theta)

    y = radius * np.sin(phi) * np.sin(theta)

    z = radius * np.cos(phi)
    
    sphere_points = np.vstack((x, y, z)).T

    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')

    # Plot your points here
    x, y, z = zip(*sphere_points)
    ax.scatter(x, y, z, c='r', marker='o')

    # Set axis limits
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1, 1)
    ax.set_zlim(-1, 1)

    # Set plot title
    ax.set_title(title)

    buf = BytesIO()
    # Save the figure to the buffer in PNG8 format with reduced definition
    fig.savefig(buf, format='jpg', dpi=72, pil_kwargs={"quality": 50})
    buf.seek(0)
    string = base64.b64encode(buf.read())
    plt.close(fig)

    return string.decode('utf-8')



def html_one_result(i, combination, probability, string, ball_properties_list, size):
    output = "<div class='result'><h1>"
    # Access the ball properties for the specific draw using draw_index
    combination_str = ",".join(
        f"{ball}<font size=\"-5\">(freq = {ball_properties_list[-1][ball]['frequence']:.2f}%, ecart = {ball_properties_list[-1][ball]['ecart']})</font>"
        for ball in combination
    )
    output += f"{combination_str}</h1>"
    output += f"<h3>Score : {probability}</h3>"
    output += f'<img src="data:image/png;base64,{create_plot_from_comb(combination, probability, f"Combinaison de {size} nombres les {string} n°{i}", i)}"/>'
    output += "</div>"
    return output

def launch_file(file_name):
    try:
        if platform.system() == 'Windows':
            os.startfile(f"{file_name}.html")
        elif platform.system() == 'Darwin':  # macOS
            subprocess.run(['open', f"{file_name}.html"])
        else:  # Linux and other Unix-like systems
            subprocess.run(['xdg-open', f"{file_name}.html"])
    except Exception as e:
        print(f"An error occurred: {e}")

def list_to_french_string(numbers):
    if not numbers:
        return ""
    if len(numbers) == 1:
        return str(numbers[0])
    if len(numbers) == 2:
        return f"{numbers[0]} et {numbers[1]}"
    
    # For lists with more than two elements
    return ", ".join(map(str, numbers[:-1])) + f", et {numbers[-1]}"



def html_showstats(start, complete, data):
    
    import time

    debut = start.strftime('%a %d %B %Y %H:%M:%S')
    elapsed = complete - start
    #Extract days, hours, minutes, and seconds from timedelta. 
    days = elapsed.days
    hours, remainder = divmod(elapsed.seconds, 3600)
    minutes, seconds = divmod(remainder,60)
    fin = complete.strftime('%a %d %B %Y %H:%M:%S')

    return f"<h4 align='center'>D&eacute;but : {debut}<br >Dur&eacute;e : {days} jours, {hours} heures, {minutes} minutes et {seconds} secondes<br />Fin : {fin}</h4><hr width='25%'><h4 align='center'>Nombre d'it&eacute;rations : {data['nombre_de_simulations']}<br />Nom du script : {data['nom_du_script']}</br>Num&eacute;ros requis : {data['numeros_requis']}<br />Donn&eacute;es analys&eacute;es : {data['etendue_des_donnees_analysees']}</h4>"

def html_grille_keno(highlight_numbers):
    rows = 14
    columns = 5
    table_html = "<table border='1' cellspacing='0' cellpadding='0'>"
    
    for i in range(rows):
        table_html += "<tr>"
        
        for j in range(columns):
            number = i * columns + j + 1
            
            if number <= rows * columns:
                if number in highlight_numbers:
                    table_html += f"<td bgcolor='red'><center><b>{number}</b></center></td>"
                else:
                    table_html += f"<td><center>{number}</center></td>"
            else:
                table_html += "<td></td>"
        
        table_html += "</tr>"
    
    table_html += "</table>"
    return table_html