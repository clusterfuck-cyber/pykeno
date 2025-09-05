import datetime
import time

def html_showtime(start, complete):
	
	debut = start.strftime('%a %d %B %Y %H:%M:%S')
	elapsed = complete - start
	#Extract days, hours, minutes, and seconds from timedelta. 
	days = elapsed.days
	hours, remainder = divmod(elapsed.seconds, 3600)
	minutes, seconds = divmod(remainder,60)
	fin = complete.strftime('%a %d %B %Y %H:%M:%S')

	return f"""<h4 align="center">D&eacute;but : {debut}</h4><h4 align="center">Dur&eacute;e : {days} jours, {hours} heures, {minutes} minutes et {seconds} secondes</h4><h4 align="center">Fin : {fin}</h4>"""
