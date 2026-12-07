
import time

from app_detector import get_active_app
from database import create_table, save_usage
from restriction_manager import check_and_restrict


# Create database table if it doesn't exist
create_table()


# Store usage time temporarily for reports
usage_data = {}


# Wait until a valid application is detected
current_app = get_active_app()

while current_app is None:
    time.sleep(0.5)
    current_app = get_active_app()


# Initialize timers
last_check = time.monotonic()
last_report = time.monotonic()


print("TimeLock usage tracking started!")
print("Currently tracking:", current_app)


try:

    while True:

        # Wait for one second
        time.sleep(1)

        # Get current time
        now = time.monotonic()

        # Calculate elapsed time
        elapsed = now - last_check

        # Detect active application
        new_app = get_active_app()

        # If detection fails, skip this cycle
        if new_app is None:
            last_check = now
            continue

        # Update temporary usage data
        usage_data[current_app] = usage_data.get(current_app, 0) + elapsed

        # Save usage to SQLite
        save_usage(current_app, elapsed)

        # Check the application's time limit
        check_and_restrict(current_app)

        # Detect application switch
        if new_app != current_app:

            current_app = new_app

            print("\nSwitched to:", current_app)

        # Update checking time
        last_check = now

        # Display report every five seconds
        if now - last_report >= 5:

            last_report = now

            print("\n-------- Usage Report --------")

            for app, seconds in usage_data.items():
                print(f"{app}: {seconds:.1f} seconds")


except KeyboardInterrupt:

    print("\nTimeLock tracking stopped!")
