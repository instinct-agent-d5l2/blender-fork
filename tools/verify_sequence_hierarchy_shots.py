"""Hierarchy shot/event groups agree with Shot Manager and preserve native strips/markers."""
import bpy
from types import SimpleNamespace
import fork_hierarchy as h

sc = bpy.context.scene
sc.timeline_markers.clear()

# Keep these marker cases explicit: native camera cut, tagged shot without a
# camera, tagged shot with a camera, and an ordinary event marker.
e = sc.timeline_markers.new('Plain event', frame=5)
n = sc.timeline_markers.new('Native camera cut', frame=10)
n.camera = sc.camera
x = sc.timeline_markers.new('Explicit needs camera', frame=20)
x['fork_shot'] = True
b = sc.timeline_markers.new('Explicit camera shot', frame=30)
b['fork_shot'] = True
b.camera = sc.camera

snapshot = [
    (m.name, m.frame, m.camera, dict(m.items()))
    for m in sc.timeline_markers
]

class Layout:
    def __init__(self):
        self.ops = []

    def prop(self, *args, **kwargs):
        pass

    def operator(self, op, **kwargs):
        val = SimpleNamespace()
        self.ops.append((op, val))
        return val

    def box(self):
        return self

    def row(self, **kwargs):
        return self

    def label(self, **kwargs):
        pass


def drawn_rows(layout):
    return [
        (value.name, value.kind)
        for op, value in layout.ops
        if op == 'fork.sequence_item'
    ]


def expected_native_strip_rows(scene, query=''):
    """Mirror the panel's documented native-strip grouping and ordering."""
    editor = scene.sequence_editor
    if editor is None:
        return []

    groups = (
        'Dialogue',
        'Music',
        'Sound Effects',
        'Unclassified Audio',
        'Sequences / other strips',
    )
    rows = []
    for title in groups:
        strips = []
        for strip in editor.sequences_all:
            group = (
                strip.get('fork_audio_role', 'Unclassified Audio')
                if strip.type == 'SOUND'
                else 'Sequences / other strips'
            )
            if group == title and query in strip.name.casefold():
                strips.append(strip)
        rows.extend(
            (strip.name, 'STRIP')
            for strip in sorted(
                strips,
                key=lambda item: (item.channel, item.frame_final_start),
            )
        )
    return rows


def expected_marker_rows(query=''):
    shots = []
    events = []
    for marker in sorted(sc.timeline_markers, key=lambda item: item.frame):
        if query not in marker.name.casefold():
            continue
        is_shot = bool(marker.camera or marker.get('fork_shot', False))
        (shots if is_shot else events).append(
            (marker.name, 'SHOT' if is_shot else 'EVENT')
        )
    return shots + events


layout = Layout()
h.FORK_PT_sequence_hierarchy.draw(SimpleNamespace(layout=layout), bpy.context)
actual = drawn_rows(layout)
expected_markers = [
    ('Native camera cut', 'SHOT'),
    ('Explicit needs camera', 'SHOT'),
    ('Explicit camera shot', 'SHOT'),
    ('Plain event', 'EVENT'),
]
assert expected_marker_rows() == expected_markers, expected_marker_rows()
assert [row for row in actual if row[1] in {'SHOT', 'EVENT'}] == expected_markers, actual

# The shipped factory startup file intentionally contains native VSE strips
# (the demo builder creates Music, Shot 01 and Shot 02). They are a separate
# hierarchy section, not shot/event markers. Assert the panel exposes exactly
# the strips present in this scene, in the documented group/channel order.
editor = sc.sequence_editor
assert editor is not None, 'factory startup must retain its native sequence editor'
factory_strip_types = sorted((strip.name, strip.type) for strip in editor.sequences_all)
expected_factory_strip_types = [
    ('Music', 'SOUND'),
    ('Shot 01', 'COLOR'),
    ('Shot 02', 'COLOR'),
]
assert factory_strip_types == expected_factory_strip_types, (
    factory_strip_types, expected_factory_strip_types
)
expected_strips = expected_native_strip_rows(sc)
actual_strips = [row for row in actual if row[1] == 'STRIP']
assert actual_strips == expected_strips, (actual_strips, expected_strips)
assert actual == expected_markers + expected_strips, (actual, expected_markers + expected_strips)

sc.fork_sequence_search = 'native'
filtered = Layout()
h.FORK_PT_sequence_hierarchy.draw(SimpleNamespace(layout=filtered), bpy.context)
filtered_expected = expected_marker_rows('native') + expected_native_strip_rows(sc, 'native')
assert drawn_rows(filtered) == filtered_expected, (drawn_rows(filtered), filtered_expected)
assert expected_marker_rows('native') == [('Native camera cut', 'SHOT')]

# Drawing and filtering are read-only with respect to native timeline markers.
assert snapshot == [
    (m.name, m.frame, m.camera, dict(m.items()))
    for m in sc.timeline_markers
]

assert bpy.ops.fork.sequence_item(kind='SHOT', name=n.name) == {'FINISHED'}
assert sc.frame_current == 10 and n.select
assert sum(m.select for m in sc.timeline_markers) == 1
print(
    'SEQUENCE_HIERARCHY_NATIVE_EXPLICIT_SHOTS_EVENTS_STRIPS_SEARCH_SELECTION_NO_MUTATION_OK',
    flush=True,
)
