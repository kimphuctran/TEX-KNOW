"""Checked application profile for the TEX-KNOW RDF graph.

Input is the bundled file with an embedded JSON-LD context. Graph facts
describe the task. Completeness, ownership, budget and prerequisites are
closed-world application checks, not consequences of RDFS entailment.
"""
from pathlib import Path
from math import isfinite
from graphlib import TopologicalSorter
from functools import lru_cache
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal
from rdflib.namespace import XSD

TK = Namespace('https://kimphuctran.github.io/TEX-KNOW/ontology#')
PATH = Path(__file__).with_suffix('.jsonld')
# Keep a strict source contract even when the graph is edited. In particular
# the target, outcomes, post-production fields and lot IDs cannot be inputs.
HEADERS = {'brand':'M/C Brand','machine':'M/C Dia & Gauge',
           'construction':'Construction','yarn':'Yarn Count',
           'composition':'Composition','stitch':'Stich'}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_graph():
    return Graph().parse(PATH, format='json-ld')

def ancestors(edges):
    """Transitive prerequisite closure in topological order, rejecting cycles."""
    order = tuple(TopologicalSorter(dict(enumerate(edges))).static_order())
    closure = [set() for _ in edges]
    for j in order:
        for i in edges[j]:
            closure[j].add(i)
            closure[j].update(closure[i])
    return tuple(frozenset(s) for s in closure)

class Catalog:
    def __init__(self, g, scenario):
        require(scenario in ('base','ordered'), 'Unknown workflow')
        def typed(t):
            return set(g.subjects(RDF.type, t))
        def one(s,p):
            objects = list(g.objects(s,p))
            require(len(objects)==1, f'Expected one {p} for {s}')
            return objects[0]
        def val(s,p):
            return one(s,p).toPython()
        def local(v):
            require(str(v).startswith(str(TK)), 'Unknown namespace')
            return str(v)[len(str(TK)):]
        # Check domain and range against the declared types, including
        # the two subclasses of RecordField. Never infer a new field type.
        for p in typed(RDF.Property):
            domain,ran = one(p,RDFS.domain),one(p,RDFS.range)
            for s,o in g.subject_objects(p):
                require(any(t==domain or (t,RDFS.subClassOf,domain) in g
                            for t in g.objects(s,RDF.type)), 'Wrong subject type')
                if str(ran).startswith(str(XSD)):
                    require(isinstance(o,Literal) and (o.datatype==ran or
                            (ran==XSD.string and o.datatype is None and not o.language)),
                            f'Wrong value type for {p}')
                else:
                    require(o in typed(ran), f'Wrong object type for {p}')
        self.version = str(one(TK.TEX_KNOW,OWL.versionInfo))
        self.scenario = scenario
        w = {'base':TK.Base,'ordered':TK.Ordered}[scenario]
        r = one(w,TK.review)
        self.cap,self.price,self.alpha,self.tau = [val(r,p) for p in
                    (TK.cap,TK.price,TK.alpha,TK.tolerance)]
        self.reviewer = local(one(r,TK.authority))
        require(one(r,TK.authority) in typed(TK.Reviewer)-typed(TK.Agent)
                and val(r,TK.incumbent)=='greedy','Invalid review plan')
        require(0<self.cap<=1 and 0<=self.price and isfinite(self.price)
                and 0<self.alpha<1 and 0<=self.tau<=1,'Invalid review limits')
        require(typed(TK.RecordedTarget)=={TK.GSM} and TK.GSM not in typed(TK.InputField)
                and val(TK.GSM,TK.column)=='GSM' and val(TK.GSM,TK.unit)=='g/m²'
                and one(TK.GSM,TK.source)==TK.AhmedV1, 'Target mismatch')
        self.target=val(TK.GSM,TK.column)
        message=TK.GSMEstimate
        require(one(message,TK.estimates)==TK.GSM,'Wrong prediction target')
        bands=sorted(g.objects(message,TK.hasBand),key=lambda b:val(b,TK.order))
        require([val(b,TK.order) for b in bands]==[0,1,2], 'Expected three bands')
        self.cuts=[val(b,TK.maxInclusive) for b in bands[:-1]]
        require(self.cuts==[val(b,TK.minExclusive) for b in bands[1:]]
                and self.cuts[0]<self.cuts[1] and not list(g.objects(bands[0],TK.minExclusive))
                and not list(g.objects(bands[-1],TK.maxInclusive)),'Invalid boundaries')
        panels=sorted(typed(TK.Panel),key=lambda p:val(p,TK['index']))
        index={p:i for i,p in enumerate(panels)}
        require([val(p,TK['index']) for p in panels]==list(range(4)),'Expected panels 0 to 3')
        self.cost=[val(p,TK.cost) for p in panels]
        require(all(type(c) is int and c>0 for c in self.cost), 'Invalid cost')
        self.owners=[local(one(p,TK.ownedBy)) for p in panels]
        require(set(self.owners)=={'A','B'}, 'Unknown or absent agent')
        # Trace each input to one process role or one product property.
        fabric=one(TK.Knitting,TK.produces)
        roles={one(TK.Knitting,TK.usesMaterial),one(TK.Knitting,TK.usesSetting),
               one(TK.Knitting,TK.usesEquipment),one(fabric,TK.hasStructure)}
        specification=one(fabric,TK.hasSpecification)
        require(len(roles)==4 and {one(p,TK.about) for p in panels}==roles
                and specification==one(TK.GSM,TK.describes) and specification not in roles,
                'Broken process or product links')
        self.fields=[]
        used=[]
        for p in panels:
            require(one(p,TK.emits)==message, 'Wrong emitted message')
            fields=list(g.objects(p,TK.usesField))
            require(len(fields)>0,'Empty panel')
            cols=[]
            for f in fields:
                key=val(f,TK.column)
                require(f in typed(TK.InputField) and key in HEADERS and
                        val(f,TK.header)==HEADERS[key] and one(f,TK.source)==TK.AhmedV1
                        and one(f,TK.describes)==one(p,TK.about),'Invalid feature mapping')
                cols.append(key)
            used.extend(cols)
            self.fields.append(sorted(cols,key=list(HEADERS).index))
        require(sorted(used)==sorted(HEADERS), 'Incomplete or duplicated input fields')
        edges=[set() for p in panels]
        for rule in g.objects(w,TK.hasRule):
            require(rule in typed(TK.Prerequisite),'Unknown rule')
            i,j=[index[one(rule,p)] for p in (TK.beforePanel,TK.afterPanel)]
            edges[j].add(i)
        if scenario=='base':
            require(not any(edges), 'Baseline has an unexpected prerequisite')
        else:
            require(any(edges), 'Missing ordered workflow rule')
        self.pre=ancestors(edges)
        self.bits=tuple(sum(1<<j for j in row) for row in self.pre)
        self.panels=[dict(id=local(p),label=val(p,RDFS.label),owner=self.owners[i],
                          concept=val(one(p,TK.about),RDFS.label),fields=self.fields[i],
                          cost=self.cost[i]/sum(self.cost),requires=sorted(self.pre[i]))
                     for i,p in enumerate(panels)]

    def closed(self,mask):
        return all(not mask&(1<<i) or mask&b==b for i,b in enumerate(self.bits))

    def ready(self,mask,i):
        return not mask&(1<<i) and mask&self.bits[i]==self.bits[i]

@lru_cache(maxsize=2)
def catalog(scenario='base'):
    return Catalog(read_graph(),scenario)
