"""
Small in-memory knowledge base simulating company ICP (Ideal Customer Profile)
docs and product info. In a real company this would be pulled from Salesforce
Knowledge, Confluence, or a data lake. Kept as plain text here on purpose —
the retrieval technique matters more than the storage layer for a demo project.
"""

DOCUMENTS = [
    {
        "id": "icp_enterprise",
        "title": "Ideal Customer Profile - Enterprise",
        "text": (
            "Our best-fit enterprise customers have 500+ employees, an existing "
            "CRM or ERP system they want to modernize, and a dedicated IT or "
            "operations budget. They typically evaluate vendors for 2-3 months "
            "and require SOC 2 or ISO 27001 compliance. Industries: financial "
            "services, healthcare, manufacturing, retail."
        ),
    },
    {
        "id": "icp_midmarket",
        "title": "Ideal Customer Profile - Mid-Market",
        "text": (
            "Mid-market customers (50-500 employees) move faster, often "
            "deciding within 2-4 weeks. They care most about implementation "
            "speed and ease of integration with tools they already use, like "
            "Salesforce, HubSpot, or Microsoft 365. Price sensitivity is "
            "moderate to high."
        ),
    },
    {
        "id": "product_core",
        "title": "Core Product Overview",
        "text": (
            "Our platform automates data engineering and AI workflows across "
            "CRM and analytics tools. Core capabilities: RAG-based knowledge "
            "retrieval, AI agents for workflow automation, and native "
            "integration with Salesforce (Apex/Lightning) and Microsoft "
            "Fabric/Power BI for reporting."
        ),
    },
    {
        "id": "disqualifiers",
        "title": "Common Disqualifiers",
        "text": (
            "Leads are usually a poor fit if they have fewer than 10 "
            "employees, no stated budget, no clear use case beyond "
            "'exploring AI', or if the company is a competitor or reseller "
            "doing market research rather than evaluating for purchase."
        ),
    },
    {
        "id": "buying_signals",
        "title": "Strong Buying Signals",
        "text": (
            "Strong signals include mentioning a specific budget range, a "
            "named timeline ('need this live by Q1'), a specific pain point "
            "tied to current tools, or that multiple stakeholders (e.g. IT "
            "and Sales Ops) are involved in the evaluation."
        ),
    },
]
