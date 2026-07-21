"""
bot package - core trading bot logic (client, orders, validation, logging).
Kept separate from cli.py so the logic can be reused (imported, unit tested,
or wrapped in a different interface) without depending on argparse.
"""
