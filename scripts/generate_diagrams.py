"""Writes docs/diagrams/architecture.drawio (9 pages). Run: python scripts/generate_diagrams.py
Export: draw.io -x -f png -p <page, from 1> -o docs/diagrams/<n>.png docs/diagrams/architecture.drawio
"""

import pathlib
from xml.sax.saxutils import escape

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "diagrams" / "architecture.drawio"

# One color meaning on every page
OURS = "#1971C2"  # built in this repo
EXT = "#E8590C"  # outside systems and people's tools
DATA = "#2B8A3E"  # data stores, queues, caches
INFRA = "#495057"  # hosting, CI, network
RED = "#C92A2A"  # failure path
GREY = "#868E96"
FILL = {OURS: "#E7F5FF", EXT: "#FFF4E6", DATA: "#EBFBEE", INFRA: "#F1F3F5", RED: "#FFF5F5"}

# AWS architecture icon colors (official categories)
AWS_COMPUTE = "#ED7100"
AWS_DB = "#C925D1"
AWS_STORAGE = "#7AA116"
AWS_NET = "#8C4FFF"
AWS_SEC = "#DD344C"
AWS_MGMT = "#E7157B"
AWS_APP = "#E7157B"


class Page:
    def __init__(self, key, name, w=1500, h=900):
        self.key, self.name, self.w, self.h = key, name, w, h
        self.cells, self.n = [], 1

    def id(self):
        self.n += 1
        return f"{self.key}{self.n}"

    def add(self, style, value="", x=0, y=0, w=120, h=60, parent="1", edge=False, src=None, tgt=None, points=None):
        cid = self.id()
        a = f'id="{cid}" value="{escape(value, {chr(34): "&quot;"})}" style="{style}" parent="{parent}"'
        if edge:
            a += ' edge="1"' + (f' source="{src}"' if src else "") + (f' target="{tgt}"' if tgt else "")
            pts = ""
            if points:
                pts = '<Array as="points">' + "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points) + "</Array>"
            geo = f'<mxGeometry relative="1" as="geometry">{pts}</mxGeometry>'
        else:
            a += ' vertex="1"'
            geo = f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>'
        self.cells.append(f"<mxCell {a}>{geo}</mxCell>")
        return cid

    def title(self, text, sub=""):
        self.add("text;html=1;fontSize=20;fontStyle=1;align=left;verticalAlign=middle;", text, 40, 16, 1000, 32)
        if sub:
            self.add("text;html=1;fontSize=12;fontColor=#495057;align=left;verticalAlign=middle;", sub, 40, 46, 1300, 22)

    def box(self, label, x, y, w, h, color, bold=False, size=12):
        return self.add(
            f"rounded=1;arcSize=8;html=1;whiteSpace=wrap;fillColor={FILL.get(color, '#FFFFFF')};strokeColor={color};"
            f"strokeWidth=1.5;fontSize={size};{'fontStyle=1;' if bold else ''}",
            label, x, y, w, h,
        )

    def db(self, label, x, y, w=120, h=74, color=DATA):
        return self.add(
            f"shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=10;html=1;whiteSpace=wrap;fillColor={FILL[color]};"
            f"strokeColor={color};strokeWidth=1.5;fontSize=11;",
            label, x, y, w, h,
        )

    def queue(self, label, x, y, w=150, h=48):
        return self.add(
            f"shape=mxgraph.basic.layered_rect;dx=8;html=1;whiteSpace=wrap;fillColor={FILL[DATA]};strokeColor={DATA};"
            "strokeWidth=1.5;fontSize=11;",
            label, x, y, w, h,
        )

    def redis(self, label, x, y, size=54):
        # Official Redis logo shape from the draw.io "mscae" / "cisco" set is not stable; use the AWS ElastiCache icon.
        return self.aws("elasticache_for_redis", label, x, y, AWS_DB, size)

    def group(self, label, x, y, w, h, color, dashed=True):
        return self.add(
            f"rounded=1;arcSize=3;html=1;fillColor=none;{'dashed=1;' if dashed else ''}strokeColor={color};strokeWidth=2;"
            f"verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontStyle=1;fontColor={color};fontSize=12;",
            label, x, y, w, h,
        )

    def aws_group(self, kind, label, x, y, w, h, stroke, dashed=False):
        icons = {"cloud": "group_aws_cloud_alt", "region": "group_region", "vpc": "group_vpc2",
                 "public": "group_security_group", "private": "group_security_group", "az": None}
        icon = icons.get(kind)
        style = (
            f"points=[];outlineConnect=0;html=1;whiteSpace=wrap;fontSize=12;fontStyle=1;container=1;collapsible=0;"
            f"recursiveResize=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.{icon};strokeColor={stroke};fillColor=none;"
            f"verticalAlign=top;align=left;spacingLeft=30;fontColor={stroke};{'dashed=1;' if dashed else 'dashed=0;'}"
            if icon else
            f"rounded=0;html=1;fillColor=none;dashed=1;strokeColor={stroke};verticalAlign=top;align=center;fontColor={stroke};fontSize=12;fontStyle=1;"
        )
        return self.add(style, label, x, y, w, h)

    def aws(self, res, label, x, y, color, size=54):
        return self.add(
            f"sketch=0;outlineConnect=0;fontColor=#232F3E;gradientColor=none;fillColor={color};strokeColor=#ffffff;dashed=0;"
            f"verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=11;fontStyle=0;aspect=fixed;"
            f"shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{res};labelBackgroundColor=#FFFFFF;",
            label, x, y, size, size,
        )

    def person(self, label, x, y):
        return self.add(
            "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fontSize=12;"
            "strokeColor=#343A40;fillColor=#FFFFFF;",
            label, x, y, 30, 56,
        )

    def arrow(self, s, t, label="", color=GREY, dashed=False, points=None, both=False):
        return self.add(
            f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor={color};strokeWidth=1.5;"
            f"fontSize=10;labelBackgroundColor=#FFFFFF;{'dashed=1;' if dashed else ''}{'startArrow=block;startFill=1;' if both else ''}",
            label, edge=True, src=s, tgt=t, points=points,
        )

    def line(self, s, t, label=""):
        return self.add(f"endArrow=none;html=1;strokeColor={GREY};fontSize=10;labelBackgroundColor=#FFFFFF;", label, edge=True, src=s, tgt=t)

    def text(self, label, x, y, w=300, h=24, size=11, bold=False, color="#212529", align="left"):
        return self.add(
            f"text;html=1;whiteSpace=wrap;align={align};verticalAlign=middle;fontSize={size};fontColor={color};"
            f"{'fontStyle=1;' if bold else ''}",
            label, x, y, w, h,
        )

    def legend(self, x, y):
        self.text("Legend", x, y, 120, 20, 12, True)
        for i, (c, t) in enumerate([(OURS, "Built in this repo"), (EXT, "Outside system / user tool"),
                                    (DATA, "Data store / queue / cache"), (INFRA, "Hosting / CI / network"),
                                    (RED, "Failure path")]):
            self.add(f"rounded=1;html=1;fillColor={FILL[c]};strokeColor={c};strokeWidth=1.5;", "", x, y + 26 + i * 22, 16, 14)
            self.text(t, x + 24, y + 21 + i * 22, 190, 22, 11)

    def table(self, title, fields, x, y, color=DATA, w=240):
        h = 26 + 16 * len(fields)
        cid = self.add(
            f"swimlane;fontStyle=1;startSize=26;fillColor={FILL.get(color, '#fff')};strokeColor={color};html=1;fontSize=12;",
            title, x, y, w, h,
        )
        self.add("text;html=1;align=left;verticalAlign=top;spacingLeft=6;fontSize=10;whiteSpace=wrap;",
                 "<br>".join(fields), 0, 26, w, h - 26, parent=cid)
        return cid

    def az(self, path, label, x, y, size=50):
        return self.add(
            f"image;aspect=fixed;html=1;points=[];align=center;fontSize=11;image=img/lib/azure2/{path}.svg;"
            "verticalLabelPosition=bottom;verticalAlign=top;labelBackgroundColor=#FFFFFF;",
            label, x, y, size, size,
        )

    def phone(self, label, x, y, color=OURS):
        return self.add(
            f"shape=mxgraph.android.phone2;strokeWidth=2;html=1;fillColor={FILL[color]};strokeColor={color};"
            "verticalLabelPosition=bottom;verticalAlign=top;fontSize=11;whiteSpace=wrap;",
            label, x, y, 50, 90,
        )

    def state(self, label, x, y, color=OURS, w=150, h=50):
        return self.add(
            f"rounded=1;arcSize=30;html=1;whiteSpace=wrap;fillColor={FILL[color]};strokeColor={color};fontSize=11;",
            label, x, y, w, h,
        )

    def dot(self, x, y):
        return self.add("ellipse;html=1;fillColor=#212529;strokeColor=none;", "", x, y, 20, 20)

    def xml(self):
        edges = [c for c in self.cells if 'edge="1"' in c]
        others = [c for c in self.cells if 'edge="1"' not in c]
        body = '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(edges + others)
        return (
            f'<diagram id="{self.key}" name="{escape(self.name)}"><mxGraphModel dx="{self.w}" dy="{self.h}" grid="1" gridSize="10" '
            f'guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.w}" '
            f'pageHeight="{self.h}" math="0" shadow="0"><root>{body}</root></mxGraphModel></diagram>'
        )


pages = []


def msg(p, xs, a, b, label, y, color="#212529"):
    p.add(f"endArrow=block;endFill=1;html=1;strokeColor={color};fontSize=10;labelBackgroundColor=#FFFFFF;fontColor={color};", label, edge=True)
    p.cells[-1] = p.cells[-1].replace('<mxGeometry relative="1" as="geometry"></mxGeometry>',
        f'<mxGeometry relative="1" as="geometry"><mxPoint x="{xs[a]}" y="{y}" as="sourcePoint"/><mxPoint x="{xs[b]}" y="{y}" as="targetPoint"/></mxGeometry>')


def lifelines(p, cols, top=90, gap=300, x0=80, height=740):
    xs = []
    for i, (n, c) in enumerate(cols):
        x = x0 + i * gap
        xs.append(x + 90)
        p.box(f"<b>{n}</b>", x, top, 180, 40, c)
        p.add(f"line;strokeWidth=1;direction=south;html=1;dashed=1;strokeColor={GREY};", "", x + 89, top + 40, 2, height)
    return xs


# ---------- 1. Context ----------
p = Page("ctx", "1 System context", 1400, 720)
p.title("System context (C4 level 1)", "An API test and contract suite around Spring PetClinic microservices (pinned, built from source)")
dev = p.person("Developer", 70, 150)
qa = p.person("QA engineer", 70, 420)
suite = p.box("<b>API quality suite</b><br>REST Assured, Pact, Schemathesis,<br>pytest, Newman", 300, 270, 280, 100, OURS)
sut = p.box("<b>Spring PetClinic microservices</b><br>gateway + customers, visits, vets<br>(submodule 13ada3c)", 700, 270, 300, 100, EXT)
broker = p.box("<b>Pact Broker</b><br>pacts, verification results,<br>can-i-deploy", 700, 470, 300, 80, DATA)
gh = p.box("<b>GitHub Actions</b><br>release gate, gate self-test,<br>fuzz report", 300, 90, 280, 80, INFRA)
bugs = p.box("<b>Bug reports</b><br>docs/bugs (8 open)", 1080, 270, 220, 70, OURS)
p.arrow(dev, gh, "push / PR")
p.arrow(qa, suite, "writes tests, triages")
p.arrow(gh, suite, "runs")
p.arrow(suite, sut, "HTTP")
p.arrow(suite, broker, "publish, verify, ask")
p.arrow(suite, bugs, "findings", dashed=True, points=[(440, 620), (1190, 620)])
p.legend(1150, 450)
pages.append(p)

# ---------- 2. Containers ----------
p = Page("cnt", "2 Containers", 1600, 860)
p.title("Containers (C4 level 2)", "docker compose: PetClinic built from the submodule, plus Pact Broker on Postgres")
p.group("PetClinic (system under test)", 40, 90, 900, 520, EXT)
cfg = p.box("<b>config-server</b> :8888", 70, 130, 200, 50, EXT)
disc = p.box("<b>discovery-server</b> :8761<br>Eureka", 300, 130, 200, 50, EXT)
gw = p.box("<b>api-gateway</b> :8080<br>Spring Cloud Gateway (WebFlux)<br>/api/gateway/owners/{id} joins data", 560, 120, 340, 80, EXT)
cus = p.box("<b>customers-service</b> :8081<br>owners, pets, pet types", 70, 300, 250, 60, EXT)
vis = p.box("<b>visits-service</b> :8082", 360, 300, 230, 60, EXT)
vet = p.box("<b>vets-service</b> :8083", 640, 300, 230, 60, EXT)
for svc, x in ((cus, 135), (vis, 415), (vet, 695)):
    d = p.db("HSQLDB<br>in-memory", x, 420, 120, 80)
    p.arrow(svc, d, "JDBC")
p.arrow(gw, cus, "lb://customers-service", points=[(620, 250), (195, 250)])
p.arrow(gw, vis, "lb://visits-service", points=[(730, 270), (475, 270)])
p.arrow(gw, vet, "/api/vet/**", points=[(840, 270), (755, 270)])
p.text("Each service: springdoc /v3/api-docs (build-time addition), seed data at start", 70, 560, 800, 24, 11)
p.group("Pact Broker (profile broker)", 990, 90, 560, 300, DATA)
pb = p.box("<b>pact-broker</b> :9292<br>2.124.0, basic auth", 1030, 140, 230, 60, DATA)
pdb = p.db("pact-db<br>Postgres 18", 1320, 130, 150, 90)
p.arrow(pb, pdb, "SQL")
p.group("Test runners (repo)", 40, 650, 1510, 170, OURS)
ra = p.box("<b>api-tests</b> (Maven, JUnit 6)<br>REST Assured 7, Pact JVM 4.7", 70, 700, 300, 70, OURS)
st = p.box("<b>Schemathesis 4.36</b> CLI<br>+ pytest properties", 420, 700, 260, 70, OURS)
nm = p.box("<b>Newman 6</b><br>Postman collection", 730, 700, 230, 70, OURS)
pc = p.box("<b>pact-cli</b><br>publish, can-i-deploy", 1010, 700, 230, 70, OURS)
p.arrow(ra, gw, "HTTP via gateway", points=[(220, 630), (920, 630), (920, 160)])
p.arrow(st, cus, "fuzz (direct)", points=[(550, 615), (55, 615), (55, 330)])
p.arrow(nm, gw, "", points=[(845, 645), (935, 645), (935, 180)])
p.arrow(pc, pb, "HTTP", points=[(1125, 420)])
p.legend(1250, 440)
pages.append(p)

# ---------- 3. Deployment (CI) ----------
p = Page("dep", "3 CI deployment", 1600, 820)
p.title("Deployment: GitHub Actions runners", "Four jobs; three start their own stack, so fuzz writes never reach the gate's data")
p.group("consumer-contracts", 40, 100, 340, 220, OURS)
p.box("Install gateway jar<br>(repackage skipped)", 70, 140, 280, 50, OURS)
p.box("Pact consumer tests<br>-> artifact: pacts", 70, 220, 280, 60, OURS)
p.group("release-gate (blocks the release)", 430, 100, 520, 640, RED, dashed=False)
steps = ["docker compose build (submodule)", "up -d --wait: 6 services + broker", "publish pacts (version = commit SHA)",
         "verify providers, publish results", "can-i-deploy  (gate)", "REST Assured api suite", "Newman collection", "record-deployment production (main)"]
prev = None
for i, s_ in enumerate(steps):
    b = p.box(s_, 470, 140 + i * 72, 440, 50, RED if "gate" in s_ else INFRA, bold="gate" in s_)
    if prev:
        p.arrow(prev, b, "")
    prev = b
p.group("gate-self-test", 1000, 100, 260, 260, INFRA)
p.box("BREAK_CONTRACT=1<br>telephone -> phone", 1020, 140, 220, 60, RED)
p.box("can-i-deploy<br>must say no", 1020, 240, 220, 60, INFRA)
p.group("fuzz-and-known-bugs (report only)", 1000, 400, 560, 300, INFRA)
p.box("own stack", 1030, 440, 200, 40, INFRA)
p.box("known-bug JUnit tag (8)", 1030, 500, 240, 40, INFRA)
p.box("pytest properties", 1030, 560, 240, 40, INFRA)
p.box("Schemathesis CLI, seed 20261214", 1030, 620, 300, 40, INFRA)
p.box("job summary + JUnit artifacts", 1300, 440, 230, 40, DATA)
p.text("All jobs after consumer-contracts run in parallel.", 40, 760, 800, 24, 11)
p.legend(80, 400)
pages.append(p)

# ---------- 4. Data flow ----------
p = Page("df", "4 Data flow", 1600, 760)
p.title("Data flow: from code to a release decision")
code = p.box("<b>PetClinic code</b><br>(submodule)", 40, 140, 200, 60, EXT)
gen = p.box("springdoc<br>/v3/api-docs", 300, 140, 180, 60, EXT)
cur = p.box("<b>curate_openapi.py</b><br>paths, 400/404, required,<br>maxLength from schema.sql", 540, 130, 260, 80, OURS)
spec = p.box("contracts/openapi/*.json<br>(curated contract)", 860, 140, 240, 60, DATA)
fz = p.box("Schemathesis + pytest", 1160, 140, 220, 60, OURS)
rep = p.box("fuzz report,<br>docs/bugs", 1420, 140, 150, 60, DATA)
for a, b in [(code, gen), (gen, cur), (cur, spec), (spec, fz), (fz, rep)]:
    p.arrow(a, b, "")
gwc = p.box("<b>gateway client classes</b><br>CustomersServiceClient,<br>VisitsServiceClient", 40, 360, 260, 80, EXT)
ct = p.box("Pact consumer tests<br>(mock servers)", 360, 370, 220, 60, OURS)
pj = p.box("pacts (JSON)", 640, 375, 160, 50, DATA)
br = p.db("Pact Broker", 860, 350, 160, 100)
pv = p.box("provider verification<br>vs running services", 1100, 370, 240, 60, OURS)
gate = p.box("<b>can-i-deploy</b><br>yes / no", 1100, 520, 240, 60, RED)
for a, b in [(gwc, ct), (ct, pj), (pj, br)]:
    p.arrow(a, b, "")
p.arrow(br, pv, "pacts for provider")
p.arrow(pv, br, "results", dashed=True, points=[(1220, 470), (940, 470)])
p.arrow(br, gate, "matrix", points=[(940, 550)])
p.legend(80, 540)
pages.append(p)

# ---------- 5. Sequence ----------
p = Page("seq", "5 Sequence", 1600, 900)
p.title("Sequence: release gate for one commit", "Happy path in black, breaking provider change in red")
xs = lifelines(p, [("CI job", INFRA), ("Pact mock", OURS), ("Pact Broker", DATA), ("customers-service", EXT), ("visits-service", EXT)], gap=290)
msg(p, xs, 0, 1, "consumer tests: gateway client -> mock (GET /owners/1, /pets/visits)", 170)
msg(p, xs, 0, 2, "publish pacts (version = SHA, branch)", 220)
msg(p, xs, 2, 0, "pacts for customers-service, visits-service", 260)
msg(p, xs, 0, 3, "state 'owner 1 exists with a pet' + replay GET /owners/1", 310)
msg(p, xs, 3, 0, "200 body matches", 345)
msg(p, xs, 0, 4, "state 'a pet without visits' -> injected petId; replay", 395)
msg(p, xs, 4, 0, "200 {items: []}", 430)
msg(p, xs, 0, 2, "publish verification results", 475)
msg(p, xs, 0, 2, "can-i-deploy (gateway, customers, visits @ SHA)", 520)
msg(p, xs, 2, 0, "yes -> API suites, Newman, record-deployment", 555)
p.add(f"rounded=1;arcSize=4;html=1;whiteSpace=wrap;fillColor=none;strokeColor={RED};strokeWidth=1.5;fontSize=12;align=left;verticalAlign=top;spacingLeft=12;spacingTop=6;",
      "<b>alt: breaking change (gate-self-test)</b>", 50, 600, 1460, 250)
msg(p, xs, 0, 3, "replay GET /owners/1", 650, RED)
msg(p, xs, 3, 0, "200 but 'telephone' is now 'phone'", 690, RED)
p.text("Pact: Actual map is missing the following keys: telephone", 120, 705, 900, 22, 10, color=RED)
msg(p, xs, 0, 2, "publish failed result; can-i-deploy", 750, RED)
msg(p, xs, 2, 0, "no (exit 1): release blocked", 790, RED)
pages.append(p)

# ---------- 6. Use cases ----------
p = Page("uc", "6 Use cases", 1400, 760)
p.title("Use cases")
dev = p.person("Developer", 80, 200)
qa = p.person("QA engineer", 80, 470)
ci = p.person("CI", 1260, 330)
p.group("API quality suite", 260, 90, 880, 630, OURS)
items = [("Run API suite locally", 290, 130), ("Add a consumer expectation (pact)", 290, 210), ("See why a release is blocked", 290, 290),
         ("Triage a fuzz finding into a bug report", 290, 400), ("Mark a defect as known-bug", 290, 480), ("Regenerate contracts after upgrade", 290, 560),
         ("Verify providers", 720, 160), ("Gate the release (can-i-deploy)", 720, 250), ("Prove the gate blocks a break", 720, 340),
         ("Fuzz all operations, report", 720, 430), ("Record deployment", 720, 520)]
els = [p.add(f"ellipse;html=1;whiteSpace=wrap;fillColor={FILL[OURS]};strokeColor={OURS};fontSize=11;", t, x, y, 380, 56) for t, x, y in items]
for i in range(3):
    p.line(dev, els[i])
for i in range(3, 6):
    p.line(qa, els[i])
for i in range(6, 11):
    p.line(ci, els[i])
pages.append(p)

# ---------- 7. Modules ----------
p = Page("mod", "7 Modules", 1600, 820)
p.title("Modules and classes")
p.group("api-tests (Maven)", 30, 90, 1000, 700, OURS)
api = p.table("support.ApiTest", ["RequestSpecification via gateway", "newOwner(): unique data"], 60, 130)
env = p.table("support.Env", ["GATEWAY_URL, CUSTOMERS_URL, ...", "defaults: localhost"], 340, 130)
mh = p.table("support.MockHost", ["rewrites http://customers-service", "to the Pact mock server"], 620, 130)
r1 = p.table("rest.OwnersApiTest", ["CRUD, 6 invalid inputs", "JSON schema"], 60, 300)
r2 = p.table("rest.PetsAndVisitsApiTest", ["pets, visits, gateway join"], 340, 300)
r3 = p.table("rest.KnownBugsTest @known-bug", ["BUG-001 .. BUG-008"], 620, 300, RED)
c1 = p.table("CustomersServiceClientPactTest", ["consumer api-gateway"], 60, 470)
c2 = p.table("VisitsServiceClientPactTest", ["fromProviderState(petId)"], 340, 470)
pvb = p.table("ProviderVerification", ["HttpTestTarget, selectors"], 620, 470)
pv1 = p.table("CustomersServiceProviderTest", ["@State owner 1"], 500, 630)
pv2 = p.table("VisitsServiceProviderTest", ["@State pets 7,8; no visits"], 760, 630)
for a in (r1, r2, r3):
    p.arrow(a, api, "")
for a in (c1, c2):
    p.arrow(a, mh, "")
inh = f"endArrow=block;endFill=0;html=1;strokeColor={GREY};"
p.add(inh, "", edge=True, src=pv1, tgt=pvb)
p.add(inh, "", edge=True, src=pv2, tgt=pvb)
p.group("other suites", 1070, 90, 500, 700, OURS)
p.table("scripts/curate_openapi.py", ["ERRORS, REQUIRED, REQUEST_RULES", "generated -> curated"], 1100, 130, OURS, 300)
p.table("fuzz/test_properties.py", ["owner round-trip", "batch visits only for asked pets"], 1100, 290, OURS, 300)
p.table("postman collection", ["10 requests, 38 assertions", "chained ids"], 1100, 450, OURS, 300)
p.table("scripts/ci/pact.sh", ["publish, can-i-deploy,", "record-deployment"], 1100, 610, INFRA, 300)
pages.append(p)

# ---------- 8. ERD ----------
p = Page("erd", "8 ERD", 1500, 700)
p.title("Data model under test", "customers-service and visits-service own separate databases; visits.pet_id is not a foreign key")
own = p.table("owners", ["<b>id</b>", "first_name VARCHAR(30)", "last_name VARCHAR(30)", "address VARCHAR(255)", "city VARCHAR(80)", "telephone VARCHAR(12)"], 60, 110, EXT, 260)
pet = p.table("pets", ["<b>id</b>", "name VARCHAR(30)", "birth_date", "<i>type_id</i>", "<i>owner_id</i>"], 420, 110, EXT, 240)
typ = p.table("types", ["<b>id</b>", "name VARCHAR(80)"], 760, 110, EXT, 220)
vis = p.table("visits (visits-service)", ["<b>id</b>", "pet_id (no FK)", "visit_date", "description VARCHAR(8192)"], 420, 400, DATA, 280)
vet = p.table("vets / specialties (vets-service)", ["vets, specialties, vet_specialties"], 860, 400, DATA, 300)
rel = f"edgeStyle=entityRelationEdgeStyle;html=1;endArrow=ERmandOne;startArrow=ERzeroToMany;strokeColor={GREY};"
p.add(rel, edge=True, src=pet, tgt=own)
p.add(rel, edge=True, src=pet, tgt=typ)
p.add(f"edgeStyle=entityRelationEdgeStyle;html=1;endArrow=ERmandOne;startArrow=ERzeroToMany;strokeColor={RED};dashed=1;", "logical only", edge=True, src=vis, tgt=pet)
p.text("Column sizes feed maxLength in the curated contract (BUG-002: the code does not check them).", 60, 600, 1000, 24, 11)
pages.append(p)

# ---------- 9. States ----------
p = Page("st", "9 State machines", 1500, 760)
p.title("State machines", "Top: a pact version in the broker. Bottom: a fuzz finding")
s0 = p.dot(40, 165)
pub = p.state("published", 100, 150)
pend = p.state("pending<br>(first time)", 340, 60, EXT)
ver = p.state("verified", 600, 150, DATA)
fail = p.state("verification failed", 340, 250, RED, 170)
dep = p.state("deployed<br>(production)", 860, 150, DATA)
p.arrow(s0, pub)
p.arrow(pub, pend, "new content", points=[(175, 85)])
p.arrow(pend, ver, "provider passes", points=[(675, 85)])
p.arrow(pub, ver, "provider passes")
p.arrow(pub, fail, "provider fails", points=[(175, 275)])
p.arrow(fail, ver, "provider fixed", dashed=True, points=[(675, 275)])
p.arrow(ver, dep, "can-i-deploy yes + record-deployment")
p.text("Pending pacts never block a provider build; failed results block can-i-deploy.", 100, 330, 900, 22, 11)
f0 = p.dot(40, 515)
fnd = p.state("finding", 100, 500, EXT)
cf = p.state("contract gap<br>(fix curate rules)", 360, 410, INFRA, 170)
bug = p.state("bug report +<br>known-bug test", 360, 590, RED, 170)
fx = p.state("fixed upstream:<br>test turns green", 680, 590, DATA, 170)
rg = p.state("regression test<br>(tag removed)", 960, 590, DATA, 170)
p.arrow(f0, fnd)
p.arrow(fnd, cf, "spec was wrong", points=[(175, 435)])
p.arrow(fnd, bug, "code is wrong (reproduced)", points=[(175, 615)])
p.arrow(bug, fx, "")
p.arrow(fx, rg, "")
p.legend(1200, 380)
pages.append(p)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text('<mxfile host="generate_diagrams.py">' + "".join(pg.xml() for pg in pages) + "</mxfile>\n", encoding="utf-8")
print(f"wrote {OUT} ({len(pages)} pages)")
