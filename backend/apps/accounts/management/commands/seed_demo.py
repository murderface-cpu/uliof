"""Seed Haki Yetu with realistic demo data - users, organisations, cases, resources, events.

Idempotent: deletes existing demo data first when --flush is passed.
"""
import random
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import Role, User, UserProfile
from apps.cases.models import (
    Case,
    CaseDocument,
    CaseReferral,
    CaseSafety,
    CaseType,
    CaseUpdate,
)
from apps.cms.models import Announcement, Hero, Page
from apps.events.models import Event, EventRegistration
from apps.referrals.models import Organisation, Service
from apps.reports.models import DonorReport, FieldReport, ImpactMetric
from apps.resources.models import Resource, ResourceCategory, ResourceTag

SETTLEMENT_ZONES = ["kaptembwo", "rhonda", "mwariki", "kivumbini", "flamingo"]
CASE_TYPES = ["gbv", "land", "custody", "economic", "health", "child_rights", "other"]
SEVERITIES = ["low", "medium", "high", "critical"]
STATUSES = ["intake", "assessment", "active", "referred", "escalated", "resolved", "closed"]


class Command(BaseCommand):
    help = "Seed Haki Yetu with realistic demo data."

    def add_arguments(self, parser):
        parser.add_argument("--flush", action="store_true", help="Delete existing demo data first")

    def handle(self, *args, **options):
        if options["flush"]:
            self.stdout.write(self.style.WARNING("Flushing demo data…"))
            CaseUpdate.objects.all().delete()
            CaseDocument.objects.all().delete()
            CaseSafety.objects.all().delete()
            CaseReferral.objects.all().delete()
            Case.all_objects.all().delete()
            EventRegistration.objects.all().delete()
            Event.all_objects.all().delete()
            FieldReport.all_objects.all().delete()
            ImpactMetric.objects.all().delete()
            DonorReport.objects.all().delete()
            Resource.all_objects.all().delete()
            ResourceCategory.objects.all().delete()
            ResourceTag.objects.all().delete()
            Service.objects.all().delete()
            Organisation.all_objects.all().delete()
            Announcement.objects.all().delete()
            Hero.objects.all().delete()
            Page.all_objects.all().delete()
            CaseType.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            Role.objects.all().delete()

        self._seed_roles()
        self._seed_users()
        self._seed_cms()
        self._seed_case_types()
        self._seed_resources()
        self._seed_organisations()
        self._seed_events()
        self._seed_cases()
        self._seed_field_reports()
        self._seed_donor_reports()
        self._seed_impact_metrics()
        self.stdout.write(self.style.SUCCESS("✓ Demo data seeded."))

    # ── helpers ───────────────────────────────────────────────────────────
    def _seed_roles(self):
        for name, desc in [
            ("superadmin", "Full system access"),
            ("content_manager", "Manages CMS, resources, events"),
            ("case_officer", "Manages cases, referrals"),
            ("field_officer", "Field data collection, case creation"),
            ("paralegal", "Legal aid, case intake"),
            ("partner_org", "External partner view"),
            ("donor", "Read-only impact dashboards"),
        ]:
            Role.objects.get_or_create(name=name, defaults={"description": desc})
        self.stdout.write("  roles: 7")

    def _seed_users(self):
        # Super admin
        admin, created = User.objects.get_or_create(
            email="admin@hakiyetu.org",
            defaults={
                "full_name": "Wanjiku Admin",
                "role": "superadmin",
                "is_staff": True,
                "is_superuser": True,
                "preferred_language": "en",
            },
        )
        if created:
            admin.set_password("Demo!Pass2026")
            admin.save()
            self.stdout.write("  superadmin: admin@hakiyetu.org / Demo!Pass2026")

        seeds = [
            ("officer.kaptembwo@hakiyetu.org", "Faith Achieng", "case_officer", "kaptembwo"),
            ("officer.rhonda@hakiyetu.org", "Mercy Wairimu", "case_officer", "rhonda"),
            ("paralegal.mwariki@hakiyetu.org", "Brian Otieno", "paralegal", "mwariki"),
            ("field.kivumbini@hakiyetu.org", "Linet Chebet", "field_officer", "kivumbini"),
            ("field.flamingo@hakiyetu.org", "Esther Njambi", "field_officer", "flamingo"),
            ("content@hakiyetu.org", "Peter Kamau", "content_manager", ""),
            ("donor@foundsa.org", "Susan Mwangi", "donor", ""),
            ("partner@amkeni.org", "Joseph Korir", "partner_org", "kaptembwo"),
        ]
        for email, name, role, zone in seeds:
            u, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "full_name": name,
                    "role": role,
                    "settlement_zone": zone,
                    "preferred_language": "en",
                    "is_staff": role in {"superadmin", "content_manager"},
                },
            )
            if created:
                u.set_password("Demo!Pass2026")
                u.save()
                UserProfile.objects.get_or_create(user=u)
        self.stdout.write(f"  users: {User.objects.count()} total")

    def _seed_cms(self):
        Hero.objects.get_or_create(
            headline="Your Rights Are Real.",
            defaults={
                "headline_sw": "Haki Zako Ni za Kweli.",
                "tagline": "Confidential support, legal aid, and safe pathways for women in Nakuru's informal settlements.",
                "tagline_sw": "Msaada wa siri, msaada wa kisheria, na njia salama kwa wanawake katika makazi yasiyo rasmi Nakuru.",
                "cta_label": "Get Help",
                "cta_label_sw": "Pata Msaada",
                "cta_link": "/get-help",
                "is_active": True,
            },
        )

        for slug, title, body in [
            ("about", "About Haki Yetu", "Haki Yetu (\"Our Rights\") is a community-rooted platform …"),
            ("privacy-policy", "Privacy Policy", "Haki Yetu is committed to protecting your privacy in accordance with the Kenya Data Protection Act 2019 …"),
            ("terms-of-service", "Terms of Service", "By using Haki Yetu you agree to the following terms …"),
            ("safeguarding", "Safeguarding Policy", "We follow international safeguarding standards to protect survivors …"),
            ("data-protection", "Data Protection Notice", "How we collect, process, store, and erase personal data …"),
        ]:
            Page.objects.get_or_create(
                slug=slug,
                defaults={"title": title, "body": body, "is_published": True,
                          "show_in_footer": slug != "about", "meta_description": f"{title} - Haki Yetu"},
            )

        Announcement.objects.get_or_create(
            title="National GBV Hotline: 1195",
            defaults={"kind": "info", "body": "Free, confidential, 24/7.", "is_active": True},
        )
        self.stdout.write("  cms: hero, 5 pages, 1 announcement")

    def _seed_case_types(self):
        for slug, name in [
            ("gbv", "Gender-Based Violence"),
            ("land", "Land / Housing"),
            ("custody", "Child Custody"),
            ("economic", "Economic Abuse"),
            ("health", "Health / Reproductive"),
            ("child_rights", "Child Rights"),
        ]:
            CaseType.objects.get_or_create(slug=slug, defaults={"name": name})
        self.stdout.write("  case types: 6")

    def _seed_resources(self):
        categories = [
            ("legal-rights", "Legal Rights", "Haki za Kisheria", "scale", 1),
            ("health", "Health & Reproductive Rights", "Afya na Uzazi", "heart", 2),
            ("land", "Land & Housing", "Ardhi na Nyumba", "home", 3),
            ("economic", "Economic Empowerment", "Uwezeshaji Kiuchumi", "briefcase", 4),
            ("safety", "Safety & Protection", "Usalama", "shield", 5),
            ("child-rights", "Child Rights", "Haki za Watoto", "users", 6),
            ("documentation", "Documentation Guides", "Mwongozo wa Hati", "file-text", 7),
            ("policy", "Policy & Advocacy", "Sera na Utetezi", "megaphone", 8),
        ]
        for slug, name, name_sw, icon, order in categories:
            ResourceCategory.objects.get_or_create(
                slug=slug,
                defaults={"name": name, "name_sw": name_sw, "icon": icon, "order": order},
            )

        tag_names = ["GBV", "Legal Aid", "Police", "Constitution", "Women's Rights", "Tenant", "Land Tenure", "Counselling"]
        for n in tag_names:
            ResourceTag.objects.get_or_create(name=n)

        resources = [
            ("Know Your Rights: GBV Survivors", "Haki Zako: Waathiriwa wa GBV", "legal-rights", "GBV", "A plain-language guide to the rights of GBV survivors under Kenyan law, the Sexual Offences Act, and the Protection Against Domestic Violence Act 2015."),
            ("Filing a Police Abstract: Step by Step", "Jinsi ya Kupata Hati ya Polisi", "legal-rights", "Police", "How to obtain a police abstract (P3 form) after an incident, what to bring, and what to expect."),
            ("Land Tenure in Informal Settlements", "Umiliki wa Ardhi katika Makazi Yasiyo Rasmi", "land", "Land Tenure", "Understanding your land rights, succession, and the Community Land Act 2016."),
            ("Tenant Rights & Eviction Protections", "Haki za Mpangaji na Ulinzi wa Kufukuzwa", "land", "Tenant", "What protections exist against arbitrary eviction and what to do if you are served a notice."),
            ("Reproductive Health & Consent", "Afya ya Uzazi na Idhini", "health", "Women's Rights", "Your rights to consent, contraception, maternal care, and post-rape medical care."),
            ("Starting a Village Savings Group", "Kuanzisha Kikundi cha Kuweka Akiba", "economic", "Women's Rights", "How to organise, govern, and grow a table-banking savings group in your settlement."),
            ("When to Call 1195: GBV Hotline", "Lini Kupiga 1195: Simu ya GBV", "safety", "GBV", "What to expect when you call the national GBV hotline, and what information is helpful to have ready."),
            ("Documenting Incidents Safely", "Kurekodi Matukio kwa Usalama", "documentation", "Police", "How to safely keep records of incidents, including offline and screenshot options."),
            ("Children's Rights in Custody Cases", "Haki za Watoto katika Kesi za Ulezi", "child-rights", "Legal Aid", "A guide to custody hearings and the best interests of the child principle."),
            ("Advocacy Toolkit", "Zana za Utetezi", "policy", "Women's Rights", "Tools and templates for community advocacy and engaging duty bearers."),
        ]
        content_manager = User.objects.filter(role="content_manager").first()
        for title, title_sw, cat_slug, tag_name, body in resources:
            cat = ResourceCategory.objects.get(slug=cat_slug)
            r, created = Resource.objects.get_or_create(
                title=title,
                defaults={
                    "title_sw": title_sw,
                    "slug": title.lower().replace(" ", "-")[:280],
                    "summary": body[:140],
                    "body": body + "\n\nThis article is informational and does not constitute legal advice.",
                    "category": cat,
                    "author": content_manager,
                    "language": "both",
                    "is_published": True,
                    "view_count": random.randint(20, 400),
                },
            )
            if created:
                try:
                    r.tags.add(ResourceTag.objects.get(name=tag_name))
                except ResourceTag.DoesNotExist:
                    pass
        self.stdout.write(f"  resources: {Resource.objects.count()}")

    def _seed_organisations(self):
        orgs = [
            ("Amani Counselling Centre", "cbo", "kivumbini", "+254 700 100 200", True, -0.2870, 36.0800),
            ("Nakuru Level 5 Hospital - GBV Desk", "hospital", "rhonda", "+254 700 100 201", True, -0.2900, 36.0700),
            ("Nakuru County GBV Unit", "government", "kaptembwo", "+254 700 100 202", True, -0.2950, 36.0850),
            ("Kituo cha Sheria - Nakuru", "legal_aid", "kaptembwo", "+254 700 100 203", False, -0.2860, 36.0810),
            ("CEDOVIP Nakuru", "ngo", "mwariki", "+254 700 100 204", False, -0.2820, 36.0750),
            ("Rhonda Safe House", "shelter", "rhonda", "+254 700 100 205", True, -0.2910, 36.0710),
            ("Flamingo Community Policing", "police", "flamingo", "+254 700 100 206", True, -0.2780, 36.0900),
            ("Kivumbini Women's CBO", "cbo", "kivumbini", "+254 700 100 207", False, -0.2880, 36.0820),
        ]
        for name, otype, zone, phone, is_24, lat, lng in orgs:
            org, created = Organisation.objects.get_or_create(
                name=name,
                defaults={
                    "org_type": otype, "settlement_zone": zone, "phone": phone,
                    "is_24hr": is_24, "latitude": Decimal(str(lat)), "longitude": Decimal(str(lng)),
                    "is_active": True, "address": zone.title() + ", Nakuru",
                    "description": f"{name} - community service partner in {zone.title()}.",
                },
            )
            services_for = {
                "Amani Counselling Centre": [("Trauma Counselling", True, "Mon–Sat 8am–6pm")],
                "Nakuru Level 5 Hospital - GBV Desk": [("Post-rape medical care", True, "24/7")],
                "Nakuru County GBV Unit": [("GBV case reporting", True, "24/7")],
                "Kituo cha Sheria - Nakuru": [("Legal aid clinic", True, "Tue & Thu 9am–4pm")],
                "CEDOVIP Nakuru": [("Women's rights education", True, "Mon–Fri 9am–5pm")],
                "Rhonda Safe House": [("Emergency shelter", True, "24/7")],
                "Flamingo Community Policing": [("Incident reporting", True, "24/7")],
                "Kivumbini Women's CBO": [("Economic empowerment training", True, "Wed 2–5pm")],
            }
            for sname, is_free, avail in services_for.get(name, []):
                Service.objects.get_or_create(
                    organisation=org, service_name=sname,
                    defaults={"is_free": is_free, "availability": avail, "description": sname},
                )
        self.stdout.write(f"  organisations: {Organisation.objects.count()}")

    def _seed_events(self):
        organiser = User.objects.filter(role="content_manager").first()
        for i, (title, etype, zone, start_offset, capacity) in enumerate([
            ("Legal Aid Clinic - Kaptembwo", "legal_clinic", "kaptembwo", 7, 30),
            ("Women's Rights Workshop", "training", "mwariki", 14, 50),
            ("Community Dialogue - Flamingo", "community_meeting", "flamingo", 21, 80),
            ("Webinar: Domestic Violence Act Explained", "webinar", "", 28, 200),
            ("Outreach: Kivumbini", "outreach", "kivumbini", 35, 40),
        ]):
            start = timezone.now() + timedelta(days=start_offset)
            Event.objects.get_or_create(
                title=title,
                defaults={
                    "title_sw": title,
                    "slug": title.lower().replace(" ", "-")[:240],
                    "description": f"{title} - open to women, paralegals, and community leaders in {zone or 'all zones'}.",
                    "event_type": etype,
                    "location": zone.title() + " Community Hall" if zone else "Online",
                    "settlement_zone": zone,
                    "start_datetime": start,
                    "end_datetime": start + timedelta(hours=3),
                    "capacity": capacity,
                    "is_online": etype == "webinar",
                    "meeting_link": "https://meet.hakiyetu.org/" + title.split()[0].lower() if etype == "webinar" else "",
                    "organiser_name": "Haki Yetu",
                    "organiser_user": organiser,
                    "is_published": True,
                },
            )
        self.stdout.write(f"  events: {Event.objects.count()}")

    def _seed_cases(self):
        officers = list(User.objects.filter(role__in=["case_officer", "paralegal"]))
        if not officers:
            return
        survivors_pool = []
        for i in range(8):
            email = f"survivor{i+1}@hakiyetu.demo"
            u, c = User.objects.get_or_create(
                email=email,
                defaults={"full_name": f"Survivor {i+1}", "role": "public", "preferred_language": "sw" if i % 2 else "en"},
            )
            if c:
                u.set_password("Demo!Pass2026")
                u.save()
            survivors_pool.append(u)

        random.seed(42)
        for i in range(24):
            zone = random.choice(SETTLEMENT_ZONES)
            ctype = random.choice(CASE_TYPES)
            severity = random.choice(SEVERITIES)
            status = random.choice(STATUSES)
            is_anon = random.random() < 0.4
            survivor = None if is_anon else random.choice(survivors_pool)
            officer = next((o for o in officers if o.settlement_zone == zone), random.choice(officers))
            created = timezone.now() - timedelta(days=random.randint(0, 90))
            case_status = "closed" if status == "closed" else status
            case = Case.objects.create(
                type=ctype, severity=severity, status=case_status,
                title=f"Case #{i+1} - {ctype.title()} in {zone.title()}",
                description=(
                    f"Reporter described an incident involving {ctype} in the {zone.title()} area. "
                    "The case has been logged and assigned for follow-up. Confidential notes attached."
                ),
                survivor=survivor,
                assigned_officer=officer,
                settlement_zone=zone,
                location_detail=f"Plot {random.randint(1, 200)}, {zone.title()} Phase {random.randint(1, 4)}",
                is_anonymous=is_anon,
                incident_at=created - timedelta(days=random.randint(1, 30)),
            )
            # backdate
            Case.objects.filter(pk=case.pk).update(created_at=created, updated_at=created)
            CaseSafety.objects.create(
                case=case,
                immediate_danger=severity in ("high", "critical") and random.random() < 0.4,
                shelter_needed=random.random() < 0.2,
                medical_needed=random.random() < 0.3,
                legal_aid_needed=random.random() < 0.5,
                counselling_needed=random.random() < 0.4,
            )
            # updates
            CaseUpdate.objects.create(
                case=case, author=officer, note="Case assigned. Initial contact attempted.",
                update_type="note", created_at=created + timedelta(hours=1),
            )
            if status not in ("intake",):
                CaseUpdate.objects.create(
                    case=case, author=officer, note=f"Status moved to {status}.",
                    update_type="status_change",
                    metadata={"new_status": status},
                    created_at=created + timedelta(days=2),
                )
        self.stdout.write(f"  cases: {Case.objects.count()}")

    def _seed_field_reports(self):
        fo = User.objects.filter(role="field_officer")
        if not fo:
            return
        for i in range(12):
            u = random.choice(list(fo))
            zone = u.settlement_zone or random.choice(SETTLEMENT_ZONES)
            FieldReport.objects.create(
                submitted_by=u, settlement_zone=zone,
                report_date=timezone.now().date() - timedelta(days=random.randint(0, 60)),
                households_reached=random.randint(10, 80),
                women_engaged=random.randint(8, 60),
                incidents_documented=random.randint(0, 8),
                services_provided=random.sample(
                    ["Counselling", "Legal aid referral", "Medical referral", "Safety planning", "Group education"],
                    k=random.randint(1, 3),
                ),
                challenges=random.choice([
                    "Limited shelter space for survivors in immediate danger.",
                    "Connectivity issues in Kivumbini hampering reporting.",
                    "Need more male-engagement programming.",
                ]),
                recommendations="Continue community dialogues and increase presence at chief's barazas.",
                status="submitted",
            )
        self.stdout.write(f"  field reports: {FieldReport.objects.count()}")

    def _seed_donor_reports(self):
        u = User.objects.filter(role="superadmin").first()
        DonorReport.objects.get_or_create(
            title="Q2 2026 Programme Impact Report",
            defaults={
                "period_start": (timezone.now() - timedelta(days=180)).date(),
                "period_end": (timezone.now() - timedelta(days=90)).date(),
                "narrative": "This quarter Haki Yetu reached X women across Y settlements…",
                "generated_by": u,
                "is_published": True,
            },
        )
        self.stdout.write(f"  donor reports: {DonorReport.objects.count()}")

    def _seed_impact_metrics(self):
        for metric in ("women_reached", "cases_opened", "cases_closed", "referrals_made"):
            for i in range(12):
                month_start = (timezone.now() - timedelta(days=30 * (12 - i))).date().replace(day=1)
                month_end = (month_start + timedelta(days=32)).replace(day=1)
                ImpactMetric.objects.get_or_create(
                    metric_name=metric,
                    period_start=month_start,
                    period_end=month_end - timedelta(days=1),
                    settlement_zone="",
                    defaults={
                        "value": Decimal(random.randint(20, 120)),
                        "source": "Field reports + case system",
                    },
                )
        self.stdout.write(f"  impact metrics: {ImpactMetric.objects.count()}")
