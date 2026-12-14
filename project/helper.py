from functools import wraps
from flask import session, redirect
from datetime import datetime, timedelta, date
import calendar


#Taken from cs50s Finance
def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function

def date_calc(start_date, frequency):
    """Calculate the correct date for the next monthly payment"""
    #Months by their days
    thirty_d = [4,6,9,11]
    thirtyone_d = [1,3,5,7,8,10,12]

    due_date = start_date

    if frequency == "Weekly":
        active_period = timedelta(days=7)
        due_date += active_period

    elif frequency == "Monthly":
        new_month = start_date.month +1
        new_year = start_date.year
        if new_month > 12:
            new_month = 1
            new_year +=1

        start_day = start_date.day
        last_day = calendar.monthrange(new_year, new_month)[1]
        upcoming_day = min(start_day, last_day)

        due_date = date(new_year, new_month, upcoming_day)

    elif frequency == "Yearly":
        start_year = start_date.year
        new_year = start_date.year + 1
        start_month = start_date.month
        start_day = start_date.day
        new_day = calendar.monthrange(new_year, start_month)[1]
        upcoming_day = min(start_day, new_day)
        due_date = date(new_year, start_month, upcoming_day)

    return due_date




