import mysql.connector
from mysql.connector import Error
from flask import Flask, render_template, request, redirect, url_for, flash
import datetime

# --- 1. SET UP FLASK APP ---
app = Flask(__name__)
# A 'secret_key' is required for Flask to show messages (like "Book added!").
app.secret_key = 'your_very_secret_key_change_this'

# --- 2. DATABASE CONNECTION CONFIGURATION ---
# IMPORTANT: Change 'YOUR_PASSWORD' to your actual MySQL root password.
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Kaustubh@sql1',
    'database': 'library_db'
}

# Function to create a database connection
def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Error connecting to MySQL Database: {e}")
        return None

# --- 3. MAIN APPLICATION ROUTE (Home Page) ---
@app.route('/')
def index():
    conn = get_db_connection()
    if not conn:
        return "Database connection failed!", 500

    cursor = conn.cursor(dictionary=True) # dictionary=True lets us use column names
    
    # Fetch all data to display on the page
    cursor.execute("SELECT * FROM Books")
    books = cursor.fetchall()
    
    cursor.execute("SELECT * FROM Members")
    members = cursor.fetchall()
    
    # This complex query joins all three tables to get a readable report
    cursor.execute("""
        SELECT 
            l.LoanID, 
            b.Title, 
            m.FirstName, m.LastName, 
            l.DateBorrowed, l.DateDue
        FROM Loans l
        JOIN Books b ON l.BookID = b.BookID
        JOIN Members m ON l.MemberID = m.MemberID
        WHERE l.DateReturned IS NULL
        ORDER BY l.DateDue
    """)
    active_loans = cursor.fetchall()

    # Get books that are available to be checked out
    cursor.execute("SELECT BookID, Title FROM Books WHERE Available > 0")
    available_books = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('index.html', 
                           books=books, 
                           members=members, 
                           active_loans=active_loans,
                           available_books=available_books)

# --- 4. ROUTES FOR ADDING DATA ---

@app.route('/add_book', methods=['POST'])
def add_book():
    # Get data from the form
    title = request.form['title']
    author = request.form['author']
    isbn = request.form['isbn']
    quantity = int(request.form['quantity'])
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # The SQL query to insert a new book
    # We set 'Available' to be the same as 'Quantity' for a new book
    try:
        cursor.execute(
            "INSERT INTO Books (Title, Author, ISBN, Quantity, Available) VALUES (%s, %s, %s, %s, %s)",
            (title, author, isbn, quantity, quantity)
        )
        conn.commit() # commit() saves the changes to the database
        flash('Book added successfully!', 'success')
    except Error as e:
        flash(f'Error adding book: {e}', 'error')
    
    cursor.close()
    conn.close()
    
    return redirect(url_for('index')) # Redirect back to the home page

@app.route('/add_member', methods=['POST'])
def add_member():
    firstname = request.form['firstname']
    lastname = request.form['lastname']
    email = request.form['email']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO Members (FirstName, LastName, Email) VALUES (%s, %s, %s)",
            (firstname, lastname, email)
        )
        conn.commit()
        flash('Member registered successfully!', 'success')
    except Error as e:
        flash(f'Error adding member: {e}', 'error')
        
    cursor.close()
    conn.close()
    
    return redirect(url_for('index'))

# --- 5. ROUTES FOR CIRCULATION (Check Out / Check In) ---

@app.route('/checkout_book', methods=['POST'])
def checkout_book():
    book_id = request.form['book_id']
    member_id = request.form['member_id']
    
    today = datetime.date.today()
    due_date = today + datetime.timedelta(days=14) # 14-day loan period
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # This is a "TRANSACTION" - a key DBMS concept.
        # Both operations must succeed, or neither should.
        
        # 1. Decrease the 'Available' count for the book
        cursor.execute("UPDATE Books SET Available = Available - 1 WHERE BookID = %s", (book_id,))
        
        # 2. Create a new record in the 'Loans' table
        cursor.execute(
            "INSERT INTO Loans (BookID, MemberID, DateBorrowed, DateDue) VALUES (%s, %s, %s, %s)",
            (book_id, member_id, today, due_date)
        )
        
        conn.commit() # Save both changes at once
        flash('Book checked out successfully!', 'success')
    except Error as e:
        conn.rollback() # If an error occurs, undo any changes
        flash(f'Error checking out book: {e}', 'error')
        
    cursor.close()
    conn.close()
    
    return redirect(url_for('index'))

@app.route('/checkin_book', methods=['POST'])
def checkin_book():
    loan_id = request.form['loan_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # This is also a transaction.
        
        # 1. Get the BookID from the loan *before* we update it
        cursor.execute("SELECT BookID FROM Loans WHERE LoanID = %s", (loan_id,))
        loan = cursor.fetchone()
        if not loan:
            flash('Loan not found!', 'error')
            return redirect(url_for('index'))
        
        book_id = loan['BookID']
        
        # 2. Mark the loan as returned
        today = datetime.date.today()
        cursor.execute(
            "UPDATE Loans SET DateReturned = %s WHERE LoanID = %s", 
            (today, loan_id)
        )
        
        # 3. Increase the 'Available' count for the book
        cursor.execute("UPDATE Books SET Available = Available + 1 WHERE BookID = %s", (book_id,))
        
        conn.commit()
        flash('Book returned successfully!', 'success')
    except Error as e:
        conn.rollback()
        flash(f'Error returning book: {e}', 'error')
        
    cursor.close()
    conn.close()
    
    return redirect(url_for('index'))

# --- 6. RUN THE APPLICATION ---
if __name__ == '__main__':
    # 'debug=True' will auto-reload the server when you save the file
    app.run(debug=True)