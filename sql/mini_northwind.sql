-- mini_northwind.sql (MySQL 8.0+)
-- Synthetic QA practice database containing intentional NULLs, unused entities,
-- and referential integrity orphans (foreign keys omitted by design).

DROP TABLE IF EXISTS OrderDetails;
DROP TABLE IF EXISTS Orders;
DROP TABLE IF EXISTS Products;
DROP TABLE IF EXISTS Categories;
DROP TABLE IF EXISTS Customers;

CREATE TABLE Categories (
    CategoryID INT PRIMARY KEY,
    CategoryName VARCHAR(100)
);

CREATE TABLE Customers (
    CustomerID VARCHAR(10) PRIMARY KEY,
    CompanyName VARCHAR(100),
    Country VARCHAR(50),
    City VARCHAR(50)
);

CREATE TABLE Products (
    ProductID INT PRIMARY KEY,
    ProductName VARCHAR(100),
    CategoryID INT,
    UnitPrice DECIMAL(10, 2),
    UnitsInStock INT,
    Discontinued TINYINT
);

CREATE TABLE Orders (
    OrderID INT PRIMARY KEY,
    CustomerID VARCHAR(10),
    OrderDate DATE,
    ShippedDate DATE,
    Freight DECIMAL(10, 2),
    ShipCountry VARCHAR(50)
);

CREATE TABLE OrderDetails (
    OrderID INT,
    ProductID INT,
    UnitPrice DECIMAL(10, 2),
    Quantity INT,
    Discount DECIMAL(4, 2)
);

INSERT INTO Categories VALUES
(1, 'Beverages'),
(2, 'Condiments'),
(3, 'Meat/Poultry'),
(4, 'Empty Category');                             -- no products

INSERT INTO Customers VALUES
('ALFKI', 'Alfreds Futterkiste', 'Germany', 'Berlin'),
('ANATR', 'Ana Trujillo', 'Mexico', 'Mexico City'),
('AROUT', 'Around the Horn', 'UK', 'London'),
('BERGS', 'Berglunds', 'Sweden', 'Lulea'),
('BLAUS', 'Blauer See', 'Germany', 'Mannheim'),
('CHOPS', 'Chop-suey Chinese', NULL, 'Bern'),      -- NULL country
('EMPTY', 'No Orders Ltd', 'USA', 'Seattle');      -- never ordered

INSERT INTO Products VALUES
(1, 'Chai', 1, 18.00, 39, 0),
(2, 'Chang', 1, 19.00, 0, 0),                      -- out of stock
(3, 'Aniseed Syrup', 2, 10.00, 13, 0),
(4, 'Mishi Kobe Beef', 3, 97.00, 29, 1),           -- discontinued
(5, 'Ikura', 3, 31.00, NULL, 0),                   -- NULL stock
(6, 'Unsold Product', 2, 5.00, 100, 0);            -- never ordered

INSERT INTO Orders VALUES
(10001, 'ALFKI', '2023-01-05', '2023-01-08', 12.50, 'Germany'),
(10002, 'ALFKI', '2023-03-10', '2023-03-12', 45.00, 'Germany'),
(10003, 'ANATR', '2023-03-15', NULL, 8.00, 'Mexico'),           -- not shipped
(10004, 'AROUT', '2023-06-01', '2023-06-05', 150.00, 'UK'),     -- high freight
(10005, 'AROUT', '2023-06-20', '2023-07-02', 22.00, 'UK'),      -- slow shipping
(10006, 'BERGS', '2023-09-09', '2023-09-10', 0.00, 'Sweden'),   -- zero freight
(10007, 'BLAUS', '2024-01-12', '2024-01-15', 75.25, 'Germany'),
(10008, 'BLAUS', '2024-02-14', NULL, NULL, 'Germany'),          -- NULL freight + unshipped
(10009, 'CHOPS', '2024-02-20', '2024-02-22', 30.00, NULL),      -- NULL ship country
(10010, 'ALFKI', '2024-03-03', '2024-03-04', 5.00, 'Germany'),
(10011, 'ANATR', '2024-04-01', '2024-04-09', 60.00, 'Mexico'),
(10012, 'ZZZZZ', '2024-04-05', '2024-04-06', 10.00, 'France'),  -- orphan customer
(10013, 'ALFKI', '2024-05-01', NULL, 3.00, 'Germany');          -- order with no details

INSERT INTO OrderDetails VALUES
(10001, 1, 18.00, 10, 0.00),
(10001, 2, 19.00, 5, 0.00),
(10002, 3, 10.00, 20, 0.10),
(10002, 4, 97.00, 2, 0.00),
(10003, 1, 18.00, 1, 0.00),
(10004, 4, 97.00, 10, 0.25),
(10004, 5, 31.00, 15, 0.00),
(10005, 2, 19.00, 100, 0.05),                      -- bulk quantity
(10006, 3, 10.00, 3, 0.00),
(10007, 5, 31.00, 8, 0.10),
(10007, 1, 18.00, 50, 0.00),
(10008, 2, 19.00, 2, 0.00),
(10009, 5, 31.00, 1, 0.00),
(10010, 1, 18.00, 30, 0.20),
(10010, 3, 10.00, 5, 0.00),
(10011, 4, 97.00, 1, 0.00),
(10012, 99, 20.00, 4, 0.00);                       -- orphan product
