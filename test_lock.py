
import sys
from pathlib import Path

sys.path.insert(0, str(Path("/home/fabiorjvr/.hermes/hermes-agent")))
from gateway.status import acquire_scoped_lock, _get_scope_lock_path, _pid_exists, _get_process_start_time, _read_json_file


print(f"Testing PID 156957: exists? {_pid_exists(156957)}")

try:
    print(f"Testing start_time for 156957: {_get_process_start_time(156957)}")
except Exception as e:
    print(f"start_time test failed: {e}")

lock_path = _get_scope_lock_path("whatsapp-session", "/home/fabiorjvr/.hermes/whatsapp/session")
print(f"Lock path: {lock_path}")
print(f"Lock path exists: {lock_path.exists()}")
if lock_path.exists():
    existing = _read_json_file(lock_path)
    print(f"Existing lock record: {existing}")

print("\nTrying to acquire lock...")
acquired, existing = acquire_scoped_lock("whatsapp-session", "/home/fabiorjvr/.hermes/whatsapp/session", metadata={"platform": "whatsapp"})
print(f"Acquired? {acquired}")
print(f"Existing? {existing}")

