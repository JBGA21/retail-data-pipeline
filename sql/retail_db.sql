
-- Disable foreign key checks temporarily
SET FOREIGN_KEY_CHECKS = 0;

-- Drop existing tables
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS departments;

-- Create departments
CREATE TABLE departments (
    department_id INT NOT NULL AUTO_INCREMENT,
    department_name VARCHAR(45) NOT NULL,
    PRIMARY KEY (department_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Create categories
CREATE TABLE categories (
    category_id INT NOT NULL AUTO_INCREMENT,
    category_department_id INT NOT NULL,
    category_name VARCHAR(45) NOT NULL,
    PRIMARY KEY (category_id),
    CONSTRAINT fk_category_department_id
        FOREIGN KEY (category_department_id)
        REFERENCES departments (department_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Create customers
CREATE TABLE customers (
    customer_id INT NOT NULL AUTO_INCREMENT,
    customer_fname VARCHAR(45) NOT NULL,
    customer_lname VARCHAR(45) NOT NULL,
    customer_email VARCHAR(45) NOT NULL,
    customer_password VARCHAR(45) NOT NULL,
    customer_street VARCHAR(255) NOT NULL,
    customer_city VARCHAR(45) NOT NULL,
    customer_state VARCHAR(45) NOT NULL,
    customer_zipcode VARCHAR(45) NOT NULL,
    PRIMARY KEY (customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Create orders
CREATE TABLE orders (
    order_id INT NOT NULL AUTO_INCREMENT,
    order_date DATETIME NOT NULL,
    order_customer_id INT NOT NULL,
    order_status VARCHAR(45) NOT NULL,
    PRIMARY KEY (order_id),
    CONSTRAINT fk_order_customer_id
        FOREIGN KEY (order_customer_id)
        REFERENCES customers (customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Create products
CREATE TABLE products (
    product_id INT NOT NULL AUTO_INCREMENT,
    product_category_id INT NOT NULL,
    product_name VARCHAR(45) NOT NULL,
    product_description VARCHAR(255),
    product_price FLOAT NOT NULL,
    product_image VARCHAR(255) NOT NULL,
    PRIMARY KEY (product_id),
    CONSTRAINT fk_product_category_id
        FOREIGN KEY (product_category_id)
        REFERENCES categories (category_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Create order_items
CREATE TABLE order_items (
    order_item_id INT NOT NULL AUTO_INCREMENT,
    order_item_order_id INT NOT NULL,
    order_item_product_id INT NOT NULL,
    order_item_quantity TINYINT NOT NULL,
    order_item_subtotal FLOAT NOT NULL,
    order_item_product_price FLOAT NOT NULL,
    PRIMARY KEY (order_item_id),
    CONSTRAINT fk_order_item_order_id
        FOREIGN KEY (order_item_order_id)
        REFERENCES orders (order_id),
    CONSTRAINT fk_order_item_product_id
        FOREIGN KEY (order_item_product_id)
        REFERENCES products (product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Enable foreign key checks
SET FOREIGN_KEY_CHECKS = 1;
