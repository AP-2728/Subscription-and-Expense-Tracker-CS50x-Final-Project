# Final Project Title: Subscription and Expense Tracker
#### Video Demo Link: https://youtu.be/yn73gdSKZEs
#### Project Description
- This project is a web-based application meant for tracking recurring subscriptions and other one time expenses.
- It was built with Flask, Flask-Session and other related libraries and was inspired from Finance of Problem Set 9.
- Its main purpose is to track personal finances and specifically recurring subscriptions and one time expenses while also providing useful information to the user.
- By organizing their subscriptions the users start to understand their spending habits and become able to organize their expenses by clearly viewing their spending.
- It is an application that I created for my personal use and it is meant for any other individual that wishes to organize their expenses as well as anyone that has recurring subscriptions.

## Project Structure/Files
- **app.py**
  - This file is the backbone of my project. It contains all of the Flask-based code that enables me to run the web application.
  - The routes implemented within contain the logic for authenticating each user when logging in and starting a session unique to them.
  - After that the Python code that links the app to the database requests, links and stores the users' information and by using it, it renders each page of the app.

- **helper.py**
  - This file contains some of the functions that hold up and reinforce the code in the app.py file.
  - Inside are the login_required and date_calc functions, one that was taken from Finance and the other that was implemented by me.
  - It is imported as a library in my main program.

- **templates**
  - This folder contains all of the html templates that are used for all the different pages of my application.
  - Other than HTML they contain jinja logic and a small script of JavaScript.
  - Each one corresponds to a different route and they serve as an extension of a layout HTML that was implemented from Finance.

- **static/styles.css**
  - This file handles the styling and colors of the application's pages that are not handled by Bootstrap's ready-made classes.
  - It improves user experience and gives the app its unique look.

- **requirements.txt**
  - This file is responsible for listing all of the required external libraries that were used to realize my app.
  - By viewing it anyone that wants to use my application can do so by downloading the required libraries to their work environment.

- **expenses.db**
  - The database is used to store three main types of information.
    - Firstly it stores the usernames and passwords of each user.
    - Secondly the recurring subscriptions.
    - Lastly the one time expenses.
  - Each type of information is stored in its unique table (namely users, subscriptions and one_time_expenses) and is identified by using a unique id assigned to each user when they register for the first time.
  - the app uses a local SQLite database that is intentionally excluded from the repository.

## Application Functionality
- **User Registration and Login**
  - When a user enters the app for the first time they are required to either register into the database with a unique username and password or to log in to their existing account while providing the credentials they set during the registration.
  - Once logged in, a unique session is created for the user, allowing them to access all of the application’s functionality.
  - This session enforces that each user can only access their own data.
  - If by any means an attempt to enter a login protected route is made the user is redirected to the login page.

- **Subscription Management**
  - From the home page of the app the user has the option to navigate their way to the subscriptions page.
  - There they have a few actions they can make depending on the information already available to the app.
  - If there are no subscriptions that belong to the user a message saying that is displayed to the screen.
  - To add a new subscription, the user clicks on the "New Subscription" button and after they are redirected to the relative page they need to fill out:
    - Name
    - Cost
    - Frequency
    - Starting day of their subscription
  - After filling out all of the fields (as they are required), they are redirected to the subscriptions page where they can view their subscription and some other useful information that the app provides:
    - Due date (the day the subscription ends and a new billing is to be made)
    - State (active/inactive; 1 meaning active and 0 inactive)
    - Actions column (enables the user to either activate/deactivate, edit, or delete their subscription)
  - The due date differs depending on the frequency of the subscription (weekly, monthly, yearly).

- **Expense Management**
  - Users can navigate to the expenses page to view all of their registered one-time expenses.
  - If no expenses are registered, a message is displayed saying exactly that.
  - To add a new expense, the user clicks the "New Expense" button, fills out the required information:
    - Name
    - Category
    - Cost
    - Date
  - After submitting, the user is redirected to the expenses page.
  - Expenses are displayed in a table format with an actions column.
    - Unlike subscriptions, expenses can only be deleted, not edited or activated/deactivated.

- **Statistics and Overview**
  - Users can access the statistics page to view their average spending for:
    - Weekly subscriptions
    - Monthly subscriptions
    - Yearly subscriptions
    - Total active subscriptions
  - A sum of one-time expenses is provided as a separate part of the page.
  - All data is displayed in a table format with titles corresponding to each category.

- **Password Management**
  - Logged-in users can change their account password through a dedicated page.
  - The current password must be provided for verification before a new password is set.
  - New passwords are securely hashed before being stored in the database.

### Technical Decisions

- **Database Design**
  - I used **SQLite** (`expenses.db`) via the CS50 `SQL` library.
  - Three main tables: `users`, `subscriptions`, and `one_time_expenses`.
  - Each table uses a unique `id` for primary keys and maintains **foreign key relationships** for user-specific data.

- **User Authentication**
  - Implemented with **hashed passwords** using `werkzeug.security` to store credentials securely.
  - Session management is handled by `Flask-Session` to create unique sessions per logged-in user.

- **Expense & Subscription Management**
  - Subscriptions: Users can add, edit, activate/deactivate, and delete subscriptions.
  - One-time expenses: Users can add and delete entries.
  - State management: Active = `1`, Inactive = `0`, Deleted = `2` (for subscriptions).
  - The due date for subscriptions is calculated dynamically based on the start date and frequency using a custom `date_calc` function.

- **Statistics Computation**
  - Summarizes subscriptions by frequency (weekly, monthly, yearly) and calculates total spending.
  - Combines subscription and one-time expense totals for a clear financial overview.

- **Code Organization**
  - `app.py` contains all Flask routes and core logic.
  - `helper.py` stores reusable functions such as `login_required` and `date_calc`.
  - Templates and static files are organized in `templates/` and `static/` folders for maintainability.
