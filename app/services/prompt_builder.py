

# it build prompt (combine pre-build prompt and ticket request)
def build_prompt(base_prompt: str, ticket) -> str:
    return f"""
{base_prompt}

TICKET DATA:
ticket_id: {ticket.ticket_id}
customer_name: {ticket.customer_name}
channel: {ticket.channel}
subject: {ticket.subject}
message: {ticket.message}
"""