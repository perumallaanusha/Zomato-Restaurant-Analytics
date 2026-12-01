-- Zomato Restaurant Analytics: MySQL 8.0 database setup
-- This script creates schema only. It does not modify either CSV file.

CREATE DATABASE IF NOT EXISTS zomato_analytics
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;

USE zomato_analytics;

-- The source CSV has no confirmed unique restaurant identifier. listing_id is
-- an import-generated surrogate key for each row/listing, not a source ID.
CREATE TABLE IF NOT EXISTS restaurant_listings (
    listing_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    url TEXT NULL,
    address TEXT NULL,
    name VARCHAR(255) NULL,
    online_order VARCHAR(20) NULL,
    book_table VARCHAR(20) NULL,
    rate DECIMAL(3,1) NULL,
    votes BIGINT UNSIGNED NULL,
    phone VARCHAR(255) NULL,
    location VARCHAR(255) NULL,
    rest_type TEXT NULL,
    dish_liked TEXT NULL,
    cuisines TEXT NULL,
    approx_cost_for_two_people DECIMAL(10,2) NULL,
    reviews_list LONGTEXT NULL,
    menu_item LONGTEXT NULL,
    listed_in_type VARCHAR(100) NULL,
    listed_in_city VARCHAR(100) NULL,
    PRIMARY KEY (listing_id),
    KEY idx_restaurant_location (location),
    KEY idx_restaurant_rate (rate),
    KEY idx_restaurant_votes (votes),
    KEY idx_restaurant_online_order (online_order),
    KEY idx_restaurant_book_table (book_table),
    KEY idx_restaurant_cost (approx_cost_for_two_people),
    KEY idx_restaurant_listing_type (listed_in_type)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;

-- Optional staging table for MySQL Workbench's Table Data Import Wizard.
-- It mirrors the CSV's 17 columns, so Workbench can import by header without
-- having to map the generated listing_id. After importing, copy the rows into
-- restaurant_listings with the INSERT statement in sql/README.md.
CREATE TABLE IF NOT EXISTS restaurant_listings_import (
    url TEXT NULL,
    address TEXT NULL,
    name VARCHAR(255) NULL,
    online_order VARCHAR(20) NULL,
    book_table VARCHAR(20) NULL,
    rate DECIMAL(3,1) NULL,
    votes BIGINT UNSIGNED NULL,
    phone VARCHAR(255) NULL,
    location VARCHAR(255) NULL,
    rest_type TEXT NULL,
    dish_liked TEXT NULL,
    cuisines TEXT NULL,
    approx_cost_for_two_people DECIMAL(10,2) NULL,
    reviews_list LONGTEXT NULL,
    menu_item LONGTEXT NULL,
    listed_in_type VARCHAR(100) NULL,
    listed_in_city VARCHAR(100) NULL
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;

-- Optional direct import (preferred for a large CSV). Replace the path with
-- the actual local path if the project is stored elsewhere. Enable LOCAL INFILE
-- in both the MySQL client connection and server when required by your setup.
-- The column list intentionally excludes listing_id; MySQL generates it.
-- Empty CSV fields are converted to SQL NULL, not the number zero.
--
-- LOAD DATA LOCAL INFILE
--   'C:/Users/SHESHI/Desktop/Zomato-Restaurant-Analytics/data/zomato_cleaned.csv'
-- INTO TABLE restaurant_listings
-- CHARACTER SET utf8mb4
-- FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' ESCAPED BY '"'
-- LINES TERMINATED BY '\n'
-- IGNORE 1 LINES
-- (@url, @address, @name, @online_order, @book_table, @rate, @votes,
--  @phone, @location, @rest_type, @dish_liked, @cuisines,
--  @approx_cost_for_two_people, @reviews_list, @menu_item,
--  @listed_in_type, @listed_in_city)
-- SET
--   url = NULLIF(@url, ''),
--   address = NULLIF(@address, ''),
--   name = NULLIF(@name, ''),
--   online_order = NULLIF(@online_order, ''),
--   book_table = NULLIF(@book_table, ''),
--   rate = NULLIF(@rate, ''),
--   votes = NULLIF(@votes, ''),
--   phone = NULLIF(@phone, ''),
--   location = NULLIF(@location, ''),
--   rest_type = NULLIF(@rest_type, ''),
--   dish_liked = NULLIF(@dish_liked, ''),
--   cuisines = NULLIF(@cuisines, ''),
--   approx_cost_for_two_people = NULLIF(@approx_cost_for_two_people, ''),
--   reviews_list = NULLIF(@reviews_list, ''),
--   menu_item = NULLIF(@menu_item, ''),
--   listed_in_type = NULLIF(@listed_in_type, ''),
--   listed_in_city = NULLIF(@listed_in_city, '');
