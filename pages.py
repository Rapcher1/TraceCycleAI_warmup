"""Content pages and their dynamic route."""

from flask import Blueprint, render_template

pages_bp = Blueprint("pages", __name__)

PAGE_CONTENT = {
    "task-tracking": {
        "title": "Reconciliation workflow",
        "subtitle": "Follow each record from declaration through recovery.",
        "body": "The proposed workflow brings declarations, collections, and recoveries together, then highlights records that need a closer look."
    },
    "team-collaboration": {
        "title": "Human review",
        "subtitle": "AI can assist the process. People remain accountable for decisions.",
        "body": "Compliance officers review flagged records, inspect the evidence, and decide whether to accept a match, request a correction, or escalate a discrepancy."
    },
    "user-guide": {
        "title": "How TraceCycle works",
        "subtitle": "A four-step path from records to a reviewable report.",
        "body": "Upload declarations, collection records, and recovery records. Reconcile likely matches using clear rules and assisted matching. Review exceptions with their supporting evidence. Prepare recovery totals with a traceable path back to source records."
    },
    "faq": {
        "title": "Frequently Asked Questions",
        "subtitle": "A few principles behind the TraceCycle proposal.",
        "body": "TraceCycle is designed to reconcile three record streams: declarations, collections, and recoveries. Automated suggestions do not change member credit on their own; a compliance officer reviews flagged records. The project proposal describes the intended MVP, and these capabilities are not yet available in the sign-in workspace."
    },
    "about": {
        "title": "About TraceCycle",
        "subtitle": "Every kilogram counted. Every member fairly credited.",
        "body": "TraceCycle is a proposed AI-assisted waste reconciliation and verification system for KEPRO. It connects member declarations with collection and recovery records, helps surface mismatches with explainable evidence, and aims to support auditable NEMA-ready reporting. The proposal prioritizes data protection, human review, and fair credit for members."
    },
    "contact": {
        "title": "Project information",
        "subtitle": "A concept shaped around KEPRO’s waste reconciliation challenge.",
        "body": "TraceCycle is being developed as an MVP proposal. The planned demonstration follows four steps: upload records, reconcile them, review exceptions, and prepare a report with data lineage. For current project details and demo access, see the repository README."
    }
}

@pages_bp.route("/page/<slug>")
def view_page(slug):
    default_title = slug.replace("-", " ").title()
    data = PAGE_CONTENT.get(slug, {
        "title": default_title,
        "subtitle": f"Explore the TraceCycle {default_title.lower()} concept.",
        "body": "TraceCycle aims to make waste records easier to reconcile and review, while keeping decisions explainable and accountable."
    })
    return render_template("page.html", page=data)
