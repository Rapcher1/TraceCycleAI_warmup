"""Content pages and their dynamic route."""

from flask import Blueprint, render_template

pages_bp = Blueprint("pages", __name__)

# Optional: Add custom titles and descriptions for specific page slugs
PAGE_CONTENT = {
    "task-tracking": {
        "title": "Task Tracking",
        "subtitle": "Keep every open and completed item organized in one place.",
        "body": "Create unlimited lists, mark items as done, and track how many open tasks remain in real time."
    },
    "team-collaboration": {
        "title": "Team Collaboration",
        "subtitle": "Built for fast, reliable daily workflows.",
        "body": "Access your personal workspace securely from any phone, tablet, or desktop browser."
    },
    "user-guide": {
        "title": "User Guide",
        "subtitle": "Get started in less than a minute.",
        "body": "1. Create an account using the portal above. 2. Enter a list name and click Create List. 3. Add items, edit text inline, or click Done to cross them off."
    },
    "faq": {
        "title": "Frequently Asked Questions",
        "subtitle": "Answers to common questions about your lists.",
        "body": "Your lists and items are saved securely on our server and stay private to your account."
    },
    "about": {
        "title": "About TraceCycle",
        "subtitle": "A clearer, more trusted trail for recycling records.",
        "body": "TraceCycle connects waste records from KEPRO members, collectors, and recyclers. It helps staff spot duplicate records, mismatches, unusual quantities, and late updates, while keeping people in control of every final decision."
    },
    "contact": {
        "title": "Contact & Support",
        "subtitle": "Need help or have feedback?",
        "body": "Reach out to our support team anytime or test out the platform by signing up through the top portal."
    }
}

@pages_bp.route("/page/<slug>")
def view_page(slug):
    # Falls back to formatting the URL slug nicely if not listed in PAGE_CONTENT
    default_title = slug.replace("-", " ").title()
    data = PAGE_CONTENT.get(slug, {
        "title": default_title,
        "subtitle": f"Welcome to the {default_title} section.",
        "body": "This is a placeholder page. You can customize its text inside pages.py."
    })
    return render_template("page.html", page=data)
