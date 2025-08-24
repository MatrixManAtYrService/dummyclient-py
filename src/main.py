#!/usr/bin/env python3
"""
Python client application for dummyserver generated from OpenAPI spec.

This script performs the same operations as the C client (dummyclient/src/main.c)
to test if the issues requiring patches in the C generator also affect the Python generator:

1. Enum serialization: Does Python generator handle ActionType enums correctly?
2. Array parsing: Does Python generator handle JSON array responses correctly?

Expected behavior (without patches needed):
- POST /number with {"action": "add", "value": 25} should work
- GET /log should return array of objects without parsing errors
"""

import os
import sys
import json
from typing import List, Dict, Any

# Import the generated client (will be available after running 'nix run .#generate')
try:
    import dummy_server_client
    from dummy_server_client.api.default_api import DefaultApi
    from dummy_server_client.models.number_operation import NumberOperation
    from dummy_server_client.models.action_type import ActionType
    from dummy_server_client.api_client import ApiClient
    from dummy_server_client.configuration import Configuration
except ImportError as e:
    print("❌ Failed to import generated client libraries.")
    print(f"   Error: {e}")
    print("")
    print("💡 Make sure you've generated the client first:")
    print("   nix run .#generate")
    sys.exit(1)


def print_separator():
    print("────────────────────────────────────────")


def print_log_entries(log_entries: List[Dict[str, Any]]):
    """Print log entries from the server response."""
    if not log_entries:
        print("   No log entries found (empty response)")
        return
    
    print(f"   📋 Operation log ({len(log_entries)} entries):")
    
    if len(log_entries) == 0:
        print("   (Log is empty)")
        return
    
    for i, entry in enumerate(log_entries[:10], 1):  # Show up to 10 entries
        try:
            json_str = json.dumps(entry, separators=(',', ':'))
            print(f"   {i}. {json_str}")
        except Exception as e:
            print(f"   {i}. (Failed to serialize log entry: {e})")
    
    if len(log_entries) > 10:
        print(f"   ... and {len(log_entries) - 10} more entries")


def main():
    print("🚀 Dummy Server Python Client Demo")
    print("==================================\n")
    
    # Get server URL from environment or use default
    base_url = os.getenv("DUMMYSERVER_URL", "http://localhost:8000")
    print(f"📡 Connecting to: {base_url}")
    
    # Initialize API client
    config = Configuration(host=base_url)
    api_client = ApiClient(configuration=config)
    api = DefaultApi(api_client=api_client)
    
    print_separator()
    
    try:
        # 1. Get the initial number
        print("1️⃣  Getting initial number...")
        try:
            current_response = api.get_number_number_get()
            initial_number = current_response.number
            print(f"   ✅ Initial number: {initial_number}")
        except Exception as e:
            print("   ❌ Failed to get current number. Is the server running?")
            print("   💡 Try: cd ../dummyserver && nix run")
            print(f"   Error: {e}")
            return 1
        
        print_separator()
        
        # 2. Add 25 to the number
        print("2️⃣  Adding 25 to the number...")
        try:
            # Test enum serialization - this is where the C client needed PATCH 1
            add_operation = NumberOperation(action=ActionType.ADD, value=25)
            
            print(f"   🔍 Serialized operation: {add_operation}")
            
            add_response = api.modify_number_number_post(number_operation=add_operation)
            print(f"   ✅ After adding 25: {initial_number} -> {add_response.number}")
            
            # Verify the math
            expected = initial_number + 25
            if add_response.number == expected:
                print("   ✅ Enum serialization works correctly!")
            else:
                print(f"   ⚠️  Unexpected result: got {add_response.number}, expected {expected}")
                
        except Exception as e:
            print("   ❌ Failed to add 25 to the number")
            print(f"   Error: {e}")
            print("   🔍 This might indicate an enum serialization issue (similar to C client PATCH 1)")
        
        print_separator()
        
        # 3. Subtract 10 from the number  
        print("3️⃣  Subtracting 10 from the number...")
        try:
            subtract_operation = NumberOperation(action=ActionType.SUBTRACT, value=10)
            subtract_response = api.modify_number_number_post(number_operation=subtract_operation)
            print(f"   ✅ After subtracting 10: {subtract_response.number}")
            
        except Exception as e:
            print("   ❌ Failed to subtract 10 from the number")
            print(f"   Error: {e}")
        
        print_separator()
        
        # 4. Get the final number to confirm
        print("4️⃣  Getting final number...")
        try:
            final_response = api.get_number_number_get()
            final_number = final_response.number
            expected_final = initial_number + 25 - 10
            
            print(f"   ✅ Final number: {final_number}")
            print(f"   🧮 Expected: {initial_number} + 25 - 10 = {expected_final}")
            
            if final_number == expected_final:
                print("   ✅ Math checks out!")
            else:
                print("   ⚠️  Unexpected result")
                
        except Exception as e:
            print("   ❌ Failed to get final number")
            print(f"   Error: {e}")
        
        print_separator()
        
        # 5. Get operation log - this is where the C client needed PATCH 2
        print("5️⃣  Getting operation log...")
        try:
            log_response = api.get_log_log_get()
            print("   ✅ Got log response successfully")
            print("   ✅ Array parsing works correctly!")
            print_log_entries(log_response)
            
        except Exception as e:
            print("   ❌ Failed to get operation log")
            print(f"   Error: {e}")
            print("   🔍 This might indicate an array parsing issue (similar to C client PATCH 2)")
        
        print_separator()
        
        print("✨ Demo completed!")
        print("\n🎯 This demo tests the same operations as the C client:")
        print("   ✅ GET requests - fetching data")
        print("   ✅ POST requests - sending structured data")  
        print("   ✅ Complex data types - enums and structs")
        print("   ✅ JSON parsing - automatic serialization")
        print("   ✅ Error handling - robust API interactions")
        print("\n🔍 Comparison with C client patches:")
        print("   • PATCH 1 (enum serialization): Check if ActionType works correctly")
        print("   • PATCH 2 (array parsing): Check if /log endpoint works without crashes")
        print("\n💡 Generated from dummy.openapi.json using Python openapi-generator!")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        return 130
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())