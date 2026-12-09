import json, sys
from neo4j import GraphDatabase

driver = GraphDatabase.driver("bolt://127.0.0.1:7687", auth=("neo4j", "flexplus123"))
with driver.session() as session:
    rows = [dict(r) for r in session.run(sys.argv[1])]
driver.close()
print(json.dumps(rows, indent=2, default=str))
