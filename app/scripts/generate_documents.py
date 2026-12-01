
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
)


BASE_DIR = Path(__file__).resolve().parent.parent

DOCUMENTS_DIR = BASE_DIR / "app" / "knowledge_base" / "documents"
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)


def generate_pdf(filename: str, title: str, sections: list[tuple[str, str]]):
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DocumentTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=15,
    )

    document = SimpleDocTemplate(
        str(DOCUMENTS_DIR / filename),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    content = [Paragraph(title, title_style)]

    for heading, body in sections:
        content.append(Spacer(1, 12))
        content.append(Paragraph(heading, styles["Heading2"]))
        content.append(Paragraph(body, styles["BodyText"]))

    document.build(content)

    print(f"Generated: {filename}")


DOCUMENTS = [
    {
        "filename": "transfer_faqs.pdf",
        "title": "Nova Bank - Transfer FAQs",
        "sections": [
            (
                "What types of transfers are supported?",
                "Nova Bank supports internal transfers between Nova Bank accounts, "
                "external bank transfers to accounts held at other banks, and "
                "transfers to supported mobile money wallets.",
            ),
            (
                "How can I initiate a transfer?",
                "Customers can initiate transfers through the Nova Bank mobile "
                "application or internet banking platform.",
            ),
            (
                "How can I check my transfer status?",
                "Customers can view transfer statuses through their transaction "
                "history. Available statuses include Pending, Processing, "
                "Completed, and Failed.",
            ),
            (
                "What should I do if I do not recognize a transaction?",
                "Customers should contact Nova Bank support immediately to report "
                "the transaction and request an investigation.",
            ),
        ],
    },
    {
        "filename": "transfer_timelines.pdf",
        "title": "Nova Bank - Transfer Processing Timelines",
        "sections": [
            (
                "Internal transfers",
                "Transfers between Nova Bank accounts are usually completed instantly.",
            ),
            (
                "External bank transfers",
                "Transfers to other banks usually take between 1 and 2 business days.",
            ),
            (
                "Mobile money transfers",
                "Transfers to supported mobile money wallets are usually completed "
                "within a few minutes, although delays may occur.",
            ),
            (
                "Weekends and public holidays",
                "External transfers initiated on weekends or public holidays may be "
                "processed on the next business day.",
            ),
            (
                "Delayed transfers",
                "Customers should contact support if an external transfer remains "
                "in processing beyond the expected processing timeline.",
            ),
        ],
    },
    {
        "filename": "fees_and_charges.pdf",
        "title": "Nova Bank - Transfer Fees and Charges",
        "sections": [
            (
                "Internal transfers",
                "Transfers between Nova Bank accounts are free of charge.",
            ),
            (
                "External bank transfers",
                "External bank transfers incur a fee of KES 50 per transaction.",
            ),
            (
                "Mobile money transfers",
                "Mobile money transfer fees depend on the amount transferred. "
                "Transfers of KES 1 to KES 1,000 cost KES 15. Transfers above "
                "KES 1,000 cost KES 30.",
            ),
            (
                "Fee disclosure",
                "Applicable fees are displayed to customers before they confirm "
                "a transfer.",
            ),
        ],
    },
    {
        "filename": "failed_and_delayed_transfers.pdf",
        "title": "Nova Bank - Failed and Delayed Transfers Policy",
        "sections": [
            (
                "Processing transactions",
                "A transaction marked as Processing is still being handled and "
                "should not automatically be considered failed.",
            ),
            (
                "Failed transactions",
                "A transaction marked as Failed could not be completed. Customers "
                "should check their account balance and transaction history.",
            ),
            (
                "Funds deducted but transfer failed",
                "If funds were deducted from a customer's account but the transfer "
                "failed, the customer should contact support for investigation.",
            ),
            (
                "Delayed external transfers",
                "External transfers that exceed the expected processing timeline "
                "should be escalated to the support team.",
            ),
        ],
    },
    {
        "filename": "refunds_and_reversals.pdf",
        "title": "Nova Bank - Refunds and Reversals Policy",
        "sections": [
            (
                "Failed transfer reversals",
                "Eligible failed transfers may be reversed after the transaction "
                "has been investigated and confirmed as unsuccessful.",
            ),
            (
                "Refund processing time",
                "Approved reversals are usually processed within 3 to 5 business days.",
            ),
            (
                "Duplicate transactions",
                "Customers who identify duplicate transactions should contact "
                "support and provide the relevant transaction references.",
            ),
            (
                "Completed transfers",
                "Completed transfers cannot automatically be reversed. Customers "
                "must contact support to request an investigation.",
            ),
        ],
    },
]


if __name__ == "__main__":
    for item in DOCUMENTS:
        generate_pdf(
            filename=item["filename"],
            title=item["title"],
            sections=item["sections"],
        )
