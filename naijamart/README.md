# NaijaMart Inventory Database

The SQL script creates `naijamart_db` and its `products` table, seeds 12 Nigerian market products, and demonstrates filtering, sorting, updates, and deletion. Prices are in Nigerian naira (NGN).

## Run locally

Use MySQL 8.0.16 or later. In MySQL Workbench, open and execute the full [SQL script](naijamart.sql).

You can also start the MySQL client in the `naijamart/` directory and run the script from the client prompt.

```sql
SOURCE naijamart.sql;
```

On a fresh database, the script inserts 12 products, updates three, and deletes one, leaving 11.

## Submission

- [Task brief](mysql_task.md)
- [MySQL query screenshots](screenshots/)
