
from storage.repository import (
    save_analysis,
    get_recent_analyses,
    save_message,
    get_recent_messages
)

# Test saving an analysis
save_analysis(
    symbol="XAUUSD",
    timeframe="M15",
    signal="NO_SIGNAL",
    analysis="Database repository test"
)

# Test saving conversation messages
save_message("user", "Hello assistant")
save_message("assistant", "Hello. Database connection is working.")

# Retrieve saved data
analyses = get_recent_analyses(5)
messages = get_recent_messages(5)

print("Analysis records:", len(analyses))
print("Conversation records:", len(messages))

print("\nLatest analysis:")
if analyses:
    print(dict(analyses[0]))

print("\nLatest conversation:")
if messages:
    print(dict(messages[0]))

print("\nRepository test completed successfully.")
