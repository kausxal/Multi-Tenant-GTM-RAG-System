from core.embedder import embedder
from core.vector_store import upsert_points
from modules.onboarding.schema import OnboardRequest

def process_onboarding(payload: OnboardRequest) -> int:
    client_id = payload.client_id
    company_name = payload.company_name
    
    chunks = []
    
    # Chunk ICP
    icp_content = f"Industries: {', '.join(payload.icp.industries)}. Company Size: {payload.icp.company_size}. Geographies: {', '.join(payload.icp.geographies)}. Titles: {', '.join(payload.icp.titles)}. Pain Points: {', '.join(payload.icp.pain_points)}. Disqualifiers: {', '.join(payload.icp.disqualifiers)}."
    chunks.append(("ICP", icp_content))
    
    # Chunk Personas
    for p in payload.personas:
        content = f"Persona Name: {p.name}. Title Patterns: {', '.join(p.title_patterns)}. Pain: {p.pain}. Hook: {p.hook}."
        chunks.append((f"Persona: {p.name}", content))
        
    # Chunk Messaging
    msg_content = f"Value Prop: {payload.messaging.value_prop}. Proof Points: {', '.join(payload.messaging.proof_points)}. Tone: {payload.messaging.tone}. Avoid: {', '.join(payload.messaging.avoid)}."
    chunks.append(("Messaging", msg_content))
    
    # Chunk Case Studies
    for cs in payload.case_studies:
        content = f"Client Type: {cs.client_type}. Result: {cs.result}. Method: {cs.method}."
        chunks.append(("Case Study", content))
        
    # Chunk Objection Handling
    for oh in payload.objection_handling:
        content = f"Objection: {oh.objection}. Response: {oh.response}."
        chunks.append(("Objection Handling", content))
        
    points = []
    for section_name, content in chunks:
        # Prepend context to each chunk
        context_prepended = f"Client: {company_name}. Section: {section_name}. Content: {content}"
        vector = embedder.embed(context_prepended)
        points.append({
            "client_id": client_id,
            "content": context_prepended,
            "source": f"onboarding_{section_name.lower().replace(' ', '_')}",
            "vector": vector,
            "metadata": {"section": section_name}
        })
        
    upsert_points("playbooks", points)
    return len(points)
