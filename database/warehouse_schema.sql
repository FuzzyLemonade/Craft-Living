-- =====================================================================
-- warehouse_schema.sql  -  the SUPERADMIN's data warehouse (simple version)
-- The Superadmin owns this database. It is here so you can test your ETL.
-- Every system sends rows into the SAME three tables; the first column
-- (Organization_ID) tells us which system a row came from.
-- =====================================================================
CREATE DATABASE IF NOT EXISTS superadmin_warehouse;
USE superadmin_warehouse;

CREATE TABLE dw_customer (
    Organization_ID    VARCHAR(20)  NOT NULL,
    Customer_ID        VARCHAR(50)  NOT NULL,
    Customer_Type      VARCHAR(20),
    Name               VARCHAR(100),
    Contact_Email      VARCHAR(100),
    Registration_Date  DATE,
    updated_at         DATETIME,
    PRIMARY KEY (Organization_ID, Customer_ID)
);

CREATE TABLE dw_inventory (
    Organization_ID    VARCHAR(20)  NOT NULL,
    Item_ID            VARCHAR(50)  NOT NULL,
    Item_Name          VARCHAR(120),
    Category           VARCHAR(50),
    Quantity_On_Hand   INT,
    Reorder_Level      INT,
    Last_Updated       DATETIME,
    Status             VARCHAR(20),
    updated_at         DATETIME,
    PRIMARY KEY (Organization_ID, Item_ID)
);

CREATE TABLE dw_sales (
    Organization_ID    VARCHAR(20)  NOT NULL,
    Order_ID           VARCHAR(50)  NOT NULL,
    Customer_ID        VARCHAR(50),
    Product_ID         VARCHAR(50)  NOT NULL,
    Quantity           INT,
    Unit_Price         DECIMAL(10,2),
    Total_Amount       DECIMAL(10,2),
    Order_Date         DATE,
    Order_Status       VARCHAR(30),
    updated_at         DATETIME,
    PRIMARY KEY (Organization_ID, Order_ID, Product_ID)
);

-- One row per ETL run per table. The ETL reads this to know "where did I stop last time?"
CREATE TABLE etl_log (
    log_id           INT AUTO_INCREMENT PRIMARY KEY,
    organization_id  VARCHAR(20) NOT NULL,
    table_name       VARCHAR(30) NOT NULL,
    rows_sent        INT NOT NULL,
    synced_up_to     DATETIME NOT NULL,      -- newest updated_at we have already sent
    run_at           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
