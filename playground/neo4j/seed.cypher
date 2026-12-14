// Neo4j playground data. MERGE creates a node or relationship only if it does not exist,
// so this file can run many times.

MERGE (asha:Student {name: "Asha Rao"})
MERGE (ben:Student {name: "Ben Thomas"})
MERGE (chen:Student {name: "Chen Wei"})
MERGE (divya:Student {name: "Divya Menon"})
MERGE (omar:Student {name: "Omar Khan"})

MERGE (nav:Project {name: "Campus Navigator"})
MERGE (crop:Project {name: "Crop Disease Classifier"})
MERGE (shell:Project {name: "Tiny Shell"})
MERGE (bin:Project {name: "Smart Dustbin"})

MERGE (python:Technology {name: "Python"})
MERGE (rust:Technology {name: "Rust"})
MERGE (react:Technology {name: "React"})
MERGE (arduino:Technology {name: "Arduino"})

MERGE (asha)-[:WORKS_ON]->(nav)
MERGE (chen)-[:WORKS_ON]->(nav)
MERGE (divya)-[:WORKS_ON]->(crop)
MERGE (asha)-[:WORKS_ON]->(crop)
MERGE (omar)-[:WORKS_ON]->(shell)
MERGE (chen)-[:WORKS_ON]->(shell)
MERGE (ben)-[:WORKS_ON]->(bin)

MERGE (nav)-[:USES]->(react)
MERGE (nav)-[:USES]->(python)
MERGE (crop)-[:USES]->(python)
MERGE (shell)-[:USES]->(rust)
MERGE (bin)-[:USES]->(arduino)

MERGE (asha)-[:KNOWS]->(python)
MERGE (chen)-[:KNOWS]->(react)
MERGE (omar)-[:KNOWS]->(rust)
MERGE (divya)-[:KNOWS]->(python)
MERGE (ben)-[:KNOWS]->(arduino);
