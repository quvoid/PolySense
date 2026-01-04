from py_clob_client.client import ClobClient
import inspect

client = ClobClient("https://clob.polymarket.com")
print(inspect.signature(client.get_trades))
print(inspect.getdoc(client.get_trades))
