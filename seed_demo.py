"""Seed synthetic customer memories into Hindsight so the demo looks production-ready.

Run once before recording:
    python seed_demo.py
"""

import agent

SEED_MEMORIES = [
    # --- Main demo customer (used in the video) ---
    (
        "Customer Rajesh Kumar, Head of Finance at Acme Corp (Enterprise plan, "
        "ticket #4821), reported that the Razorpay payment gateway failed 3 times "
        "last Tuesday during renewal billing. About $4,200 was stuck in pending state."
    ),
    (
        "For Acme Corp ticket #4821, agent suggested switching the payment method "
        "from card to UPI as a workaround; Rajesh confirmed UPI worked once but "
        "asked us to fix the root cause before the next billing cycle on the 5th."
    ),
    (
        "Rajesh Kumar prefers email updates (rajesh@acmecorp.example) and explicitly "
        "asked not to receive phone calls during India business hours. "
        "He is the primary billing contact for Acme Corp."
    ),
    (
        "Acme Corp is on the Enterprise plan ($4,200/mo), uses Razorpay as the "
        "primary gateway with Stripe as backup. Renewal date: the 5th of each month."
    ),
    # --- Other customers (makes the bank feel real) ---
    (
        "Customer Priya Sharma, IT admin at Nimbus Labs (Growth plan), opened "
        "ticket #4790: SSO login loop after their Okta certificate rotation. "
        "Fixed by re-uploading the metadata XML; she asked for a postmortem doc."
    ),
    (
        "Marcus Webb from Orbital HR (Pro plan) disputed 12 extra seats on the "
        "October invoice (ticket #4755). Credit of $288 was issued on Oct 28; "
        "he wants seat counts auto-reconciled monthly."
    ),
    (
        "Ananya Reddy, CTO at FinEdge (Enterprise plan), hit API rate limits "
        "(ticket #4802) during Diwale promo week. We raised her burst limit to "
        "500 rpm temporarily; permanent uplift quote sent, awaiting approval."
    ),
    (
        "David Chen at Kite Analytics (Pro plan) reported data export timeouts "
        "over 500k rows (ticket #4771). Workaround: chunked CSV export. "
        "He asked to be notified when the async export ships."
    ),
    (
        "Support policy learned from multiple tickets: for Enterprise customers "
        "with payment failures, always offer UPI fallback first, then schedule "
        "a gateway health check within 24 hours. Escalate to Payments team if "
        "failures exceed 2 in a week."
    ),
]


def main() -> None:
    agent.ensure_bank()
    for i, memory in enumerate(SEED_MEMORIES, start=1):
        agent.hs.retain(
            bank_id=agent.BANK_ID,
            content=memory,
            context="seeded customer history",
            document_id=f"seed_{i:02d}",
        )
        print(f"  [{i}/{len(SEED_MEMORIES)}] stored")
    print(f"\nDone — {len(SEED_MEMORIES)} memories in bank '{agent.BANK_ID}'")


if __name__ == "__main__":
    main()