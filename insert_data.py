import random
import traceback
import psycopg2
from faker import Faker
from datetime import timedelta
from utils import load_config

faker = Faker()
brand_ids = []
category_ids = []
seller_ids = []
product_ids = []
promo_ids = []

def insert_brand(cur):
    sql = """
        INSERT INTO brand (brand_name, country, created_at)
        VALUES (%s, %s, %s) RETURNING brand_id;
    """
    for _ in range(20):
        cur.execute(sql, (faker.company(), faker.country(), faker.date_time_this_decade()))
        brand_ids.append(cur.fetchone()[0])

def insert_category(cur):
    MAIN_CATEGORIES = ["Electronics", "Fashion", "Home & Garden", "Sports", "Toys"]
    SUB_CATEGORIES = ["Smartphones", "Laptops", "Dresses", "Kitchen Tools", "Running Shoes"]
    sql = """
        INSERT INTO category (category_name, parent_category_id, level, created_at)
        VALUES (%s, %s, %s, %s) RETURNING category_id;
    """
    parent_ids = []
    for main_cat in MAIN_CATEGORIES:
        cur.execute(
            sql, 
            (main_cat, None, 1, faker.date_this_year())
        )

        parent_id = cur.fetchone()[0]
        parent_ids.append(parent_id)
        category_ids.append(parent_id)

    for sub_cat in SUB_CATEGORIES:
        cur.execute(
            sql, 
            (sub_cat, random.choice(parent_ids), 2, faker.date_time_this_year())
        
        )
        category_ids.append(cur.fetchone()[0])
    
def insert_seller(cur):
    sql = """
        INSERT INTO seller (seller_name, join_date, seller_type, rating, country)
        VALUES (%s, %s, %s, %s, %s) RETURNING seller_id;
    """
    for _ in range(25):
        seller_name = faker.company() 
        join_date = faker.date_between(start_date='-4y', end_date='today') 
        seller_type = random.choice(["Official", "Marketplace"]) 
        rating = round(random.uniform(3.0, 5.0), 1) 
        country = "Vietnam"

        cur.execute(
            sql, 
            ((seller_name, join_date, seller_type, rating, country))
        )

        seller_ids.append(cur.fetchone()[0])

def insert_product(cur):
    sql = """
        INSERT INTO product(category_id, brand_id, seller_id, product_name, price, discount_price, stock_qty, rating, created_at, is_active)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING product_id;
    """
    for _ in range(1000):
        product_name = faker.catch_phrase()
        category_id = random.choice(category_ids)
        brand_id = random.choice(brand_ids)
        seller_id = random.choice(seller_ids)
        price = round(random.uniform(100000, 50000000), 2) 
        discount_price = round(price * random.uniform(0.7, 1.0), 2) 
        stock_qty = random.randint(0, 500)
        rating = round(random.uniform(3, 5), 1)
        created_at = faker.date_time_between(start_date='-3y', end_date='now')
        is_active = random.choice([True, False])
        cur.execute(
            sql,
            (category_id, brand_id, seller_id, product_name, price, discount_price, stock_qty, rating, created_at, is_active)
        )
        product_ids.append(cur.fetchone()[0])

def insert_promotion(cur):
    promo_types = ['product', 'category', 'seller', 'flash_sale']
    discount_types = ['percentage', 'fixed_amount']
    campaign_names = ["Black Friday", "Christmas", "New Year", "Back to school", "Boxing Day"]

    sql = """
        INSERT INTO promotion(promotion_name, promotion_type, discount_type, discount_value, start_date, end_date)
        VALUES (%s, %s, %s, %s, %s, %s) RETURNING promotion_id;
    """
    for _ in range(10):
        p_name = random.choice(campaign_names)
        p_type = random.choice(promo_types)
        d_type = random.choice(discount_types)
        
        if d_type == 'percentage':
            d_value = round(random.uniform(5.0, 50.0), 2)
        else:
            # Example: 50000 for 50k VND
            d_value = random.choice([20000, 50000, 100000, 200000, 500000])

        start_date = faker.date_between(start_date='-1y', end_date='today')
        duration = random.randint(30, 50)
        end_date = start_date + timedelta(days=duration)
        cur.execute(sql, (p_name, p_type, d_type, d_value, start_date, end_date))
        promo_ids.append(cur.fetchone()[0])
        
def insert_promotion_product(cur):
    sql = """
        INSERT INTO promotion_product(promotion_id, product_id, created_at)
        VALUES (%s, %s, %s) RETURNING promo_product_id;
    """
    for _ in range(100):
        product_id = random.choice(product_ids)
        promo_id = random.choice(promo_ids)
        created_at = faker.date_time_this_year()
        cur.execute(sql, (promo_id, product_id, created_at))

def insert_order():
    pass

def insert_order_item():
    pass

def insert_data():
    config = load_config()
    try:
        with psycopg2.connect(**config) as conn:
            with conn.cursor() as cur:
                insert_brand(cur)
                insert_category(cur)
                insert_seller(cur)
                insert_product(cur)
                insert_promotion(cur)
                insert_promotion_product(cur)
                insert_order()
                insert_order_item()
    except Exception as error:
        if conn:
            conn.rollback()
        traceback.print_exc()
        print(error)