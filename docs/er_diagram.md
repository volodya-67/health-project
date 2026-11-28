# ER-диаграмма

```mermaid
erDiagram
    USER ||--o{ ORDER : places
    USER ||--o{ CART_ITEM : has
    USER ||--o{ HEALTH_RECORD : records
    CATEGORY ||--o{ PRODUCT : contains
    PRODUCT ||--o{ CART_ITEM : in_cart
    PRODUCT ||--o{ ORDER_ITEM : in_order
    ORDER ||--o{ ORDER_ITEM : includes

    USER {
        int id PK
        string email UK
        string hashed_password
        string full_name
        string role
        datetime created_at
    }
    CATEGORY {
        int id PK
        string name UK
        string slug UK
    }
    PRODUCT {
        int id PK
        string name
        text description
        numeric price
        int stock
        string image_url
        int category_id FK
        datetime created_at
    }
    CART_ITEM {
        int id PK
        int user_id FK
        int product_id FK
        int quantity
    }
    ORDER {
        int id PK
        int user_id FK
        string status
        numeric total
        datetime created_at
    }
    ORDER_ITEM {
        int id PK
        int order_id FK
        int product_id FK
        int quantity
        numeric price_at_purchase
    }
    HEALTH_RECORD {
        int id PK
        int user_id FK
        date date
        numeric weight
        numeric height
        numeric bmi
        string blood_pressure
        int steps
        text notes
    }