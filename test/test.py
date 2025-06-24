
from datetime import datetime, time
from db.db import database, User
import logging


#logging.basicConfig(level=logging.DEBUG)

async def add_user():
    try:
        # Ensure the database is connected
        if not database.is_connected:
            await database.connect()

        # Get or create users
        user1, created1 = await User.objects.get_or_create(active=True, email="bogdan@test.com", password="$2b$12$OGcxWM08UmLObb30LpKszeDnvSU/OvbFH1c9ARt48n0BZsI6wAI7i")
        user2, created2 = await User.objects.get_or_create(active=True, email="andrei@test.com", password="$2b$12$QcwOu0GnhBcXtuzPrKCz4u8o06NlDUj8QHSqsdopAze/LV9oRRDGC")


        print(f"User 1 {'created' if created1 else 'exists'}: {user1.email}")
        print(f"User 2 {'created' if created2 else 'exists'}: {user2.email}")

    except Exception as e:
        print(f"Error occurred while adding users: {e}")
        #logging.error(f"Error occurred while adding users: {e}")

    # Optional: Disconnect from the database if this is the last operation
    #await database.disconnect()