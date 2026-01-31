import os
import time
import subprocess
import threading
from datetime import datetime, timedelta

def run_command(command):
    """Run a Django management command"""
    try:
        result = subprocess.run(
            ['python', 'manage.py'] + command,
            cwd=os.path.dirname(os.path.abspath(__file__)),
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode == 0:
            print(f"✅ {datetime.now()}: {command} executed successfully")
            if result.stdout:
                print(f"Output: {result.stdout}")
        else:
            print(f"❌ {datetime.now()}: {command} failed")
            if result.stderr:
                print(f"Error: {result.stderr}")
    except subprocess.TimeoutExpired:
        print(f"⏰ {datetime.now()}: {command} timed out")
    except Exception as e:
        print(f"💥 {datetime.now()}: Error running {command}: {str(e)}")

def reminder_scheduler():
    """Run reminder checks every minute"""
    print("🚀 Starting appointment reminder scheduler...")
    print("⏰ Checking for appointments every minute...")
    
    while True:
        try:
            current_time = datetime.now()
            
            # Check for appointment reminders (every minute)
            run_command(['send_appointment_reminders'])
            
            # Check for cancellation alerts (every 5 minutes)
            if current_time.minute % 5 == 0:
                run_command(['send_cancellation_alerts'])
            
            # Wait for 60 seconds before next check
            time.sleep(60)
            
        except KeyboardInterrupt:
            print("\n🛑 Scheduler stopped by user")
            break
        except Exception as e:
            print(f"💥 Scheduler error: {str(e)}")
            time.sleep(60)

if __name__ == "__main__":
    print("=" * 60)
    print("📅 Glamour Touch Appointment Scheduler")
    print("=" * 60)
    print("🔄 This scheduler will:")
    print("   • Send appointment reminders 30 minutes before")
    print("   • Send cancellation alerts immediately")
    print("   • Run continuously in the background")
    print("=" * 60)
    print("Press Ctrl+C to stop the scheduler")
    print("=" * 60)
    
    reminder_scheduler()
