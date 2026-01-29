from utils import load_config
import psycopg2

def create_tables():
    commands = (
        """
            CREATE TABLE IF NOT EXISTS brand(
                brand_id SERIAL PRIMARY KEY,
                brand_name VARCHAR(100) NOT NULL,
                country VARCHAR(50) NOT NULL,
                created_at TIMESTAMP NOT NULL
            );
        """,
        """
            CREATE TABLE IF NOT EXISTS category(
                category_id SERIAL PRIMARY KEY,
                category_name VARCHAR(100) NOT NULL,
                parent_category_id INT,
                level SMALLINT NOT NULL,
                created_at TIMESTAMP NOT NULL
            );
        """,
        """
            CREATE TABLE IF NOT EXISTS seller(
                seller_id SERIAL PRIMARY KEY,
                seller_name VARCHAR(150) NOT NULL,
                join_date DATE NOT NULL,
                seller_type VARCHAR(50) NOT NULL,
                rating DECIMAL(2,1) NOT NULL 
                    CHECK (rating >= 0 AND rating <= 5),
                country VARCHAR(50) NOT NULL
            );
        """,
        """
            CREATE TABLE IF NOT EXISTS product(
                product_id SERIAL PRIMARY KEY,
                category_id INT REFERENCES category(category_id),
                brand_id INT REFERENCES brand(brand_id),
                seller_id INT REFERENCES seller(seller_id),
                product_name VARCHAR(200) NOT NULL,
                price DECIMAL(12, 2) NOT NULL 
                    CHECK (price > 0),
                discount_price DECIMAL(12, 2),
                stock_qty INT NOT NULL 
                    CHECK (stock_qty >= 0),
                rating FLOAT 
                    CHECK (rating >= 0 AND rating <= 5),
                created_at TIMESTAMP NOT NULL,
                is_active BOOLEAN
            );
        """,
        """
            CREATE TABLE IF NOT EXISTS "order"(
                order_id SERIAL PRIMARY KEY,
                seller_id INT REFERENCES seller(seller_id),
                order_date TIMESTAMP NOT NULL,
                status VARCHAR(20) NOT NULL,
                total_amount DECIMAL(12, 2) NOT NULL
                    CHECK (total_amount > 0),
                created_at TIMESTAMP NOT NULL
            );
        """,
        """
            CREATE TABLE IF NOT EXISTS order_item(
                order_item_id SERIAL PRIMARY KEY,
                order_id INT REFERENCES "order"(order_id),
                product_id INT REFERENCES product(product_id),
                quantity INT NOT NULL 
                    CHECK (quantity > 0),
                unit_price DECIMAL(12,2) NOT NULL 
                    CHECK(unit_price > 0),
                subtotal DECIMAL(12,2) NOT NULL
                    GENERATED ALWAYS AS (quantity * unit_price) STORED
            );
        """,
        """
            CREATE TABLE IF NOT EXISTS promotion(
                promotion_id SERIAL PRIMARY KEY,
                promotion_name VARCHAR(100) NOT NULL,
                promotion_type VARCHAR(50) NOT NULL,
                discount_type VARCHAR(20) NOT NULL,
                discount_value NUMERIC(10,2) NOT NULL 
                    CHECK (discount_value > 0),
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                CHECK (end_date >= start_date) 
            );
        """,
        """
            CREATE TABLE IF NOT EXISTS promotion_product(
                promo_product_id SERIAL PRIMARY KEY,
                promotion_id INT REFERENCES promotion(promotion_id),
                product_id INT REFERENCES product(product_id),
                created_at TIMESTAMP
            );
        """,
    )
    config = load_config()
    try:
        with psycopg2.connect(**config) as conn:
            with conn.cursor() as cur:
                for command in commands:
                    cur.execute(command)
    except (psycopg2.DatabaseError, Exception) as error:
        if conn:
            conn.rollback()
        print(error)