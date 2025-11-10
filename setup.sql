-- Create a new database for our project
CREATE DATABASE IF NOT EXISTS library_db;

-- Switch to the new database to use it
USE library_db;

-- 1. Create the Books table
CREATE TABLE IF NOT EXISTS Books (
    BookID INT AUTO_INCREMENT PRIMARY KEY,
    Title VARCHAR(255) NOT NULL,
    Author VARCHAR(255) NOT NULL,
    ISBN VARCHAR(20) UNIQUE,
    Quantity INT NOT NULL,
    Available INT NOT NULL
);

-- 2. Create the Members table
CREATE TABLE IF NOT EXISTS Members (
    MemberID INT AUTO_INCREMENT PRIMARY KEY,
    FirstName VARCHAR(100) NOT NULL,
    LastName VARCHAR(100) NOT NULL,
    Email VARCHAR(255) UNIQUE NOT NULL
);

-- 3. Create the Loans table
CREATE TABLE IF NOT EXISTS Loans (
    LoanID INT AUTO_INCREMENT PRIMARY KEY,
    BookID INT,
    MemberID INT,
    DateBorrowed DATE NOT NULL,
    DateDue DATE NOT NULL,
    DateReturned DATE,
    FOREIGN KEY (BookID) REFERENCES Books(BookID) ON DELETE SET NULL,
    FOREIGN KEY (MemberID) REFERENCES Members(MemberID) ON DELETE SET NULL
);

-- Insert some sample books (including CSE and ECE related)
INSERT INTO Books (Title, Author, ISBN, Quantity, Available) VALUES
('Introduction to Algorithms', 'Thomas H. Cormen', '9780262033848', 5, 5),
('Digital Logic and Computer Design', 'M. Morris Mano', '9780132774208', 7, 7),
('Computer Networks', 'Andrew S. Tanenbaum', '9780132126953', 6, 6),
('Operating System Concepts', 'Abraham Silberschatz', '9781118063330', 5, 5),
('Microelectronic Circuits', 'Adel S. Sedra', '9780199339136', 4, 4),
('Analog and Digital Communications', 'Simon Haykin', '9780470505080', 6, 6),
('Artificial Intelligence: A Modern Approach', 'Stuart Russell', '9780136042594', 3, 3),
('Computer Organization and Design', 'David A. Patterson', '9780124077263', 5, 5),
('Data Structures and Algorithms in Java', 'Robert Lafore', '9780672324536', 5, 5),
('Signals and Systems', 'Alan V. Oppenheim', '9780138147570', 4, 4)
ON DUPLICATE KEY UPDATE Title=Title;

-- Insert 10 Indian members
INSERT INTO Members (FirstName, LastName, Email) VALUES
('Aarav', 'Sharma', 'aarav.sharma@example.edu'),
('Ananya', 'Verma', 'ananya.verma@example.edu'),
('Rohan', 'Patel', 'rohan.patel@example.edu'),
('Isha', 'Singh', 'isha.singh@example.edu'),
('Arjun', 'Gupta', 'arjun.gupta@example.edu'),
('Sneha', 'Reddy', 'sneha.reddy@example.edu'),
('Karan', 'Mehta', 'karan.mehta@example.edu'),
('Priya', 'Chowdhury', 'priya.chowdhury@example.edu'),
('Vikram', 'Nair', 'vikram.nair@example.edu'),
('Diya', 'Kapoor', 'diya.kapoor@example.edu')
ON DUPLICATE KEY UPDATE FirstName=FirstName;
