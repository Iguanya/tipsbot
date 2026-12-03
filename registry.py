"""Single source of truth for every command: who may use it and how it is described.

The Telegram "/" menu, /help and the welcome message are all GENERATED from this list, so a command can never
exist without showing up for the people allowed to use it (tests/test_commands.py enforces this).
To add a command: add a line here, write the handler, register it — the tests tell you if you forget a step."""
from dataclasses import dataclass

USER, ADMIN, OWNER = "user", "admin", "owner"
RANK = {USER: 0, ADMIN: 1, OWNER: 2}
UNKNOWN_COMMAND = "I don't know that command. Send /help to see what I can do."

G_TIPS, G_MATCHES, G_ACCOUNT, G_ABOUT = "📊 Tips & results", "⚽ Matches", "💎 Your account", "ℹ️ About & help"
G_ADMIN, G_OWNER = "🛡️ Admin", "👑 Owner"
GROUPS = [G_TIPS, G_MATCHES, G_ACCOUNT, G_ABOUT, G_ADMIN, G_OWNER]


@dataclass(frozen=True)
class Cmd:
    name: str
    role: str
    menu: str            # short text in Telegram's "/" menu
    help: str            # what /help says
    group: str
    usage: str = ""      # e.g. "<ref>"
    welcome: bool = False  # mentioned in the welcome message

    @property
    def line(self) -> str:
        return f"/{self.name}{(' ' + self.usage) if self.usage else ''} – {self.help}"


ENTRIES = [
    # ---- everyone
    Cmd("today", USER, "Latest tips", "tips from the last 24 hours", G_TIPS, welcome=True),
    Cmd("wins", USER, "Recent winning tips", "our latest winning tips", G_TIPS, welcome=True),
    Cmd("results", USER, "Recent results", "recent wins and losses, with the record", G_TIPS, welcome=True),
    Cmd("record", USER, "Our track record", "7, 30 and 90-day record", G_TIPS),
    Cmd("tip", USER, "Look up a tip", "look up any tip by its reference number", G_TIPS, "<ref>"),
    Cmd("fixtures", USER, "Upcoming matches", "upcoming matches, e.g. /fixtures epl", G_MATCHES, "[league]", welcome=True),
    Cmd("preview", USER, "Match preview", "form, absentees and head-to-head for a match", G_MATCHES, "<team>"),
    Cmd("table", USER, "League table", "league table, e.g. /table laliga", G_MATCHES, "<league>"),
    Cmd("subscribe", USER, "Get VIP access", "choose a plan and pay", G_ACCOUNT, welcome=True),
    Cmd("plans", USER, "Plans and prices", "see what each plan includes and costs", G_ACCOUNT, welcome=True),
    Cmd("status", USER, "My subscription", "your plan and when it ends", G_ACCOUNT),
    Cmd("channels", USER, "Our channels", "links to our channels", G_ACCOUNT),
    Cmd("myid", USER, "My Telegram ID", "your Telegram ID and role", G_ACCOUNT),
    Cmd("about", USER, "How our tips work", "how we choose tips", G_ABOUT),
    Cmd("support", USER, "Get help", "help with payments or access", G_ABOUT),
    Cmd("help", USER, "All commands", "this list", G_ABOUT),
    Cmd("cancel", USER, "Cancel", "cancel the current step", G_ABOUT),
    Cmd("start", USER, "Start", "show the welcome message", G_ABOUT),
    # ---- admins (owners too)
    Cmd("admin", ADMIN, "Admin panel", "control panel with buttons", G_ADMIN),
    Cmd("tips", ADMIN, "Draft tips now", "scan the markets and draft tips", G_ADMIN),
    Cmd("slips", ADMIN, "Drafts and open tips", "drafts and unsettled tips", G_ADMIN),
    Cmd("history", ADMIN, "Saved tips log", "latest saved tips and posts", G_ADMIN, "[n]"),
    Cmd("settle", ADMIN, "Settle a tip", "settle a tip by hand", G_ADMIN, "<ref> won|lost|void"),
    Cmd("pending", ADMIN, "Payments to review", "payments waiting for approval", G_ADMIN),
    Cmd("grant", ADMIN, "Grant a plan", "give someone a plan", G_ADMIN, "<id> <plan>"),
    Cmd("stats", ADMIN, "Business stats", "members, plans, revenue, expiries", G_ADMIN),
    Cmd("credits", ADMIN, "Odds API credits", "credits left on The Odds API", G_ADMIN),
    Cmd("apicheck", ADMIN, "Test odds API", "test the odds API connection", G_ADMIN),
    Cmd("statscheck", ADMIN, "Test football data", "test the football data API", G_ADMIN),
    Cmd("leagues", ADMIN, "Leagues with fixtures", "which leagues have fixtures now", G_ADMIN),
    # ---- owners only
    Cmd("revoke", OWNER, "Remove all access", "remove all of a member's access", G_OWNER, "<id>"),
    Cmd("setprice", OWNER, "Set a price", "change a plan's price", G_OWNER, "<plan> <kes> [stars]"),
    Cmd("addadmin", OWNER, "Add an admin", "make someone an admin", G_OWNER, "<id>"),
    Cmd("removeadmin", OWNER, "Remove an admin", "remove an admin", G_OWNER, "<id>"),
    Cmd("admins", OWNER, "List admins", "owners and admins", G_OWNER),
    Cmd("register_c2b", OWNER, "Register till URLs", "register your till with Daraja", G_OWNER),
]


def visible(role: str) -> list[Cmd]:
    """Commands a person with this role may use, in menu order."""
    out = [c for c in ENTRIES if RANK[c.role] <= RANK[role]]
    return sorted(out, key=lambda c: (GROUPS.index(c.group), ENTRIES.index(c)))


def names(role: str = OWNER) -> set[str]:
    return {c.name for c in visible(role)}


def menu_for(role: str) -> list[tuple[str, str]]:
    return [(c.name, c.menu) for c in visible(role)]


def help_text(role: str) -> str:
    parts, last = [], None
    for c in visible(role):
        if c.group != last:
            parts.append(("\n" if parts else "") + c.group)
            if c.group == G_ADMIN:
                parts.append("Send me any text, photo or video and I'll ask where to publish it.")
            last = c.group
        parts.append(c.line)
    return "\n".join(parts)


def welcome_commands() -> str:
    return " · ".join(f"/{c.name}" for c in ENTRIES if c.welcome and c.role == USER)