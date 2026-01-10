import asyncio
import logging
from src.utils.logger import setup_logger
from src.clients.subgraph import SubgraphClient
from src.clients.polymarket import PolymarketClient

# Configure basic logging to file
logging.basicConfig(filename='test_output.txt', level=logging.INFO, filemode='w')
logger = logging.getLogger("TestSubgraph")

async def main():
    logger.info("Testing Subgraph Client with Event Resolution...")
    subgraph = SubgraphClient()
    gamma_client = PolymarketClient()
    
    logger.info("Fetching recent fills...")
    fills = await subgraph.get_recent_fills(limit=5)
    
    if not fills:
        logger.error("No fills returned.")
    
    for fill in fills:
        maker_asset = fill.get("makerAssetId")
        taker_asset = fill.get("takerAssetId")
        
        logger.info(f"Checking Fill {fill['id']}")
        logger.info(f"  MakerAsset: {maker_asset}")
        logger.info(f"  TakerAsset: {taker_asset}")
        
        # Try resolving maker asset
        condition_id = await subgraph.get_asset_condition(maker_asset)
        
        # If not, try taker asset
        if not condition_id:
             logger.info("  Maker asset failed, trying taker asset...")
             condition_id = await subgraph.get_asset_condition(taker_asset)
             
        logger.info(f"  -> Resolved Condition ID: {condition_id}")
        
        title = "Unknown Event"
        if condition_id:
            market = await gamma_client.get_market(condition_id)
            if market:
                title = market.question
            else:
                logger.info("  -> Market not found in Gamma API for this condition.")
        
        logger.info(f"  -> Event: {title}\n")
        
    await subgraph.close()
    await gamma_client.close()
    print("Test finished. Check test_output.txt")

if __name__ == "__main__":
    if asyncio.get_event_loop_policy().__class__.__name__ == 'WindowsProactorEventLoopPolicy':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
