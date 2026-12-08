#!/usr/bin/env python3
"""
Generate patch 0070: Native Unified Outliner display mode.

Target: Blender v4.2.23

Run from the root of a clean Blender Git checkout:

    python3 tools/make_patch_0070.py

Guarantees:
- Every replacement anchor must occur exactly once.
- All replacements are validated in memory before any source is written.
- Existing staged and unstaged changes in target files are rejected.
- Source files are written only after successful preflight validation.
- git diff --check is executed.
- The resulting patch is written to:
      patches/0070-unified-native-outliner-mode.patch
"""

from pathlib import Path
import subprocess
import sys


ROOT = Path.cwd()
PATCH = ROOT / "patches" / "0070-unified-native-outliner-mode.patch"

DNA = "source/blender/makesdna/DNA_space_types.h"
DISPLAY_H = "source/blender/editors/space_outliner/tree/tree_display.hh"
DISPLAY_CC = "source/blender/editors/space_outliner/tree/tree_display.cc"
SEQUENCER_CC = (
    "source/blender/editors/space_outliner/tree/tree_display_sequencer.cc"
)
INTERN_H = "source/blender/editors/space_outliner/outliner_intern.hh"
SYNC_CC = "source/blender/editors/space_outliner/outliner_sync.cc"
RNA_CC = "source/blender/makesrna/intern/rna_space.cc"
OUTLINER_PY = "scripts/startup/bl_ui/space_outliner.py"

TARGETS = [
    DNA,
    DISPLAY_H,
    DISPLAY_CC,
    SEQUENCER_CC,
    INTERN_H,
    SYNC_CC,
    RNA_CC,
    OUTLINER_PY,
]


def git(*args):
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def fail(message):
    raise RuntimeError(message)


def main():

    # --------------------------------------------------------------
    # Checkout validation.
    # --------------------------------------------------------------

    if not (ROOT / ".git").exists():
        fail(
            "Run this script from the root of the Blender Git checkout."
        )

    result = git("rev-parse", "--is-inside-work-tree")

    if result.returncode:
        fail("Current directory is not inside a Git worktree.")

    for path in TARGETS:
        if not (ROOT / path).is_file():
            fail("Required source file is missing: " + path)

    for args in (
        ("diff", "--quiet"),
        ("diff", "--cached", "--quiet"),
    ):
        result = git(*args, "--", *TARGETS)

        if result.returncode:
            fail(
                "A target source file already has staged or unstaged "
                "changes. Restore all eight target files to the "
                "expected Blender v4.2.23 state first."
            )

    # --------------------------------------------------------------
    # Transactional in-memory replacement system.
    #
    # No source file is written by replace_once().
    # Every anchor is checked against the current in-memory buffer.
    # --------------------------------------------------------------

    buffers = {}
    line_endings = {}
    replacement_count = 0

    def load_buffer(path):

        if path in buffers:
            return

        raw = (ROOT / path).read_bytes()

        line_endings[path] = (
            b"\r\n" if b"\r\n" in raw else b"\n"
        )

        buffers[path] = raw.decode("utf-8").replace(
            "\r\n", "\n"
        )

    def replace_once(path, old, new):

        nonlocal replacement_count

        load_buffer(path)

        count = buffers[path].count(old)

        if count != 1:
            fail(
                f"\nANCHOR VALIDATION FAILED\n"
                f"File: {path}\n"
                f"Expected occurrences: 1\n"
                f"Actual occurrences: {count}\n"
                f"Anchor:\n{old!r}"
            )

        buffers[path] = buffers[path].replace(
            old, new, 1
        )

        replacement_count += 1

    # ==============================================================
    # 1. DNA: Add SO_UNIFIED = 17.
    # ==============================================================

    replace_once(
        DNA,
        "  SO_OVERRIDES_LIBRARY = 16,\n",
        "  SO_OVERRIDES_LIBRARY = 16,\n"
        "  SO_UNIFIED = 17,\n",
    )

    # ==============================================================
    # 2. Tree display declarations.
    # ==============================================================

    replace_once(
        DISPLAY_H,
        "class TreeDisplayViewLayer final : public AbstractTreeDisplay {",
        "class TreeDisplayViewLayer : public AbstractTreeDisplay {",
    )

    replace_once(
        DISPLAY_H,
        "  void add_layer_collection_objects_children(TreeElement &);\n"
        "};\n\n"
        "/* -------------------------------------------------------------------- */\n"
        "/* Library Tree-Display */",
        "  void add_layer_collection_objects_children(TreeElement &);\n"
        "};\n\n"
        "/* -------------------------------------------------------------------- */\n"
        "/* Unified Tree-Display */\n"
        "/**\n"
        " * Tree-Display combining the View Layer hierarchy with "
        "Video Sequencer strips.\n"
        " */\n"
        "class TreeDisplayUnified final : public TreeDisplayViewLayer {\n"
        " public:\n"
        "  TreeDisplayUnified(SpaceOutliner &space_outliner);\n"
        "\n"
        "  ListBase build_tree(const TreeSourceData &source_data) override;\n"
        "};\n\n"
        "/* -------------------------------------------------------------------- */\n"
        "/* Library Tree-Display */",
    )

    # ==============================================================
    # 3. Register the new display-mode factory.
    # ==============================================================

    replace_once(
        DISPLAY_CC,
        "    case SO_VIEW_LAYER:\n"
        "      return std::make_unique<TreeDisplayViewLayer>(space_outliner);\n",
        "    case SO_VIEW_LAYER:\n"
        "      return std::make_unique<TreeDisplayViewLayer>(space_outliner);\n"
        "    case SO_UNIFIED:\n"
        "      return std::make_unique<TreeDisplayUnified>(space_outliner);\n",
    )

    # ==============================================================
    # 4. Extract shared Sequencer duplicate-strip logic.
    #
    # Both TreeDisplaySequencer and TreeDisplayUnified will use
    # the same duplicate detection and grouping implementation.
    # ==============================================================

    replace_once(
        SEQUENCER_CC,
        "ListBase TreeDisplaySequencer::build_tree("
        "const TreeSourceData &source_data)\n",
        r"""/*
 * Shared duplicate-strip detection.
 *
 * Preserve the existing Sequencer display's duplicate grouping
 * behavior so Unified mode does not implement a second algorithm.
 */
static SequenceAddOp sequence_need_add_dup(Sequence *seq)
{
  if ((!seq->strip) || (!seq->strip->stripdata)) {
    return SEQUENCE_DUPLICATE_NONE;
  }

  /*
   * First check backward. If an earlier strip references the same
   * source file, this strip is already represented.
   */
  Sequence *p = seq->prev;
  while (p) {
    if ((!p->strip) || (!p->strip->stripdata)) {
      p = p->prev;
      continue;
    }

    if (STREQ(p->strip->stripdata->filename,
              seq->strip->stripdata->filename))
    {
      return SEQUENCE_DUPLICATE_NOOP;
    }

    p = p->prev;
  }

  /*
   * Check forward for later duplicates.
   */
  p = seq->next;
  while (p) {
    if ((!p->strip) || (!p->strip->stripdata)) {
      p = p->next;
      continue;
    }

    if (STREQ(p->strip->stripdata->filename,
              seq->strip->stripdata->filename))
    {
      return SEQUENCE_DUPLICATE_ADD;
    }

    p = p->next;
  }

  return SEQUENCE_DUPLICATE_NONE;
}

/*
 * Shared duplicate-strip insertion.
 */
static void sequence_add_dup(
    AbstractTreeDisplay &display,
    Sequence *seq,
    TreeElement *te,
    short index)
{
  Sequence *p = seq;

  while (p) {
    if ((!p->strip) || (!p->strip->stripdata) ||
        (p->strip->stripdata->filename[0] == '\0'))
    {
      p = p->next;
      continue;
    }

    if (STREQ(p->strip->stripdata->filename,
              seq->strip->stripdata->filename))
    {
      display.add_element(
          &te->subtree,
          nullptr,
          (void *)p,
          te,
          TSE_SEQUENCE,
          index);
    }

    p = p->next;
  }
}

ListBase TreeDisplaySequencer::build_tree(
    const TreeSourceData &source_data)
""",
    )

    # Replace existing duplicate detection with shared helper.

    replace_once(
        SEQUENCER_CC,
        """SequenceAddOp TreeDisplaySequencer::need_add_seq_dup(Sequence *seq) const
{
  if ((!seq->strip) || (!seq->strip->stripdata)) {
    return SEQUENCE_DUPLICATE_NONE;
  }

  /*
   * First check backward, if we found a duplicate
   * sequence before this, don't need it, just return.
   */
  Sequence *p = seq->prev;
  while (p) {
    if ((!p->strip) || (!p->strip->stripdata)) {
      p = p->prev;
      continue;
    }

    if (STREQ(p->strip->stripdata->filename, seq->strip->stripdata->filename)) {
      return SEQUENCE_DUPLICATE_NOOP;
    }
    p = p->prev;
  }

  p = seq->next;
  while (p) {
    if ((!p->strip) || (!p->strip->stripdata)) {
      p = p->next;
      continue;
    }

    if (STREQ(p->strip->stripdata->filename, seq->strip->stripdata->filename)) {
      return SEQUENCE_DUPLICATE_ADD;
    }
    p = p->next;
  }

  return SEQUENCE_DUPLICATE_NONE;
}""",
        """SequenceAddOp TreeDisplaySequencer::need_add_seq_dup(
    Sequence *seq) const
{
  return sequence_need_add_dup(seq);
}""",
    )

    # Replace existing duplicate insertion with shared helper.

    replace_once(
        SEQUENCER_CC,
        r"""void TreeDisplaySequencer::add_seq_dup(Sequence *seq, TreeElement *te, short index)
{
  Sequence *p = seq;
  while (p) {
    if ((!p->strip) || (!p->strip->stripdata) || (p->strip->stripdata->filename[0] == '\0')) {
      p = p->next;
      continue;
    }

    if (STREQ(p->strip->stripdata->filename, seq->strip->stripdata->filename)) {
      add_element(&te->subtree, nullptr, (void *)p, te, TSE_SEQUENCE, index);
    }
    p = p->next;
  }
}""",
        """void TreeDisplaySequencer::add_seq_dup(
    Sequence *seq, TreeElement *te, short index)
{
  sequence_add_dup(*this, seq, te, index);
}""",
    )

    # ==============================================================
    # 5. Implement Unified display.
    # ==============================================================

    replace_once(
        SEQUENCER_CC,
        "\n}  // namespace blender::ed::outliner\n",
        r"""
/* -------------------------------------------------------------------- */
/* Unified Tree-Display */

TreeDisplayUnified::TreeDisplayUnified(
    SpaceOutliner &space_outliner)
    : TreeDisplayViewLayer(space_outliner)
{
}

ListBase TreeDisplayUnified::build_tree(
    const TreeSourceData &source_data)
{
  /*
   * First construct the complete View Layer hierarchy.
   */
  ListBase tree = TreeDisplayViewLayer::build_tree(source_data);

  /*
   * Add a separate Sequence branch.
   */
  Editing *ed = SEQ_editing_get(source_data.scene);

  if (ed == nullptr) {
    return tree;
  }

  TreeElement *sequence_root = add_element(
      &tree,
      nullptr,
      const_cast<char *>("Sequence"),
      nullptr,
      TSE_GENERIC_LABEL,
      0,
      false);

  /*
   * The Sequence branch should be expanded by default.
   */
  TREESTORE(sequence_root)->flag &= ~TSE_CLOSED;

  /*
   * Use exactly the same duplicate-strip grouping algorithm as
   * the normal Video Sequencer Outliner display.
   */
  for (Sequence *seq : List<Sequence>(ed->seqbasep)) {
    SequenceAddOp op = sequence_need_add_dup(seq);

    if (op == SEQUENCE_DUPLICATE_NONE) {
      add_element(
          &sequence_root->subtree,
          nullptr,
          seq,
          sequence_root,
          TSE_SEQUENCE,
          0);
    }
    else if (op == SEQUENCE_DUPLICATE_ADD) {
      TreeElement *te = add_element(
          &sequence_root->subtree,
          nullptr,
          seq,
          sequence_root,
          TSE_SEQUENCE_DUP,
          0);

      sequence_add_dup(*this, seq, te, 0);
    }
  }

  return tree;
}

}  // namespace blender::ed::outliner
""",
    )

    # ==============================================================
    # 6. Enable filtering in Unified mode.
    # ==============================================================

    replace_once(
        INTERN_H,
        "  (ELEM((space_outliner_)->outlinevis, SO_VIEW_LAYER, SO_OVERRIDES_LIBRARY))\n",
        "  (ELEM((space_outliner_)->outlinevis, "
        "SO_VIEW_LAYER, SO_UNIFIED, SO_OVERRIDES_LIBRARY))\n",
    )

    # ==============================================================
    # 7. Selection synchronization.
    #
    # IMPORTANT:
    # The actual v4.2.23 source has blank lines after
    # outliner_viewcontext_init() and after sequence_view.
    #
    # These anchors reproduce those blank lines exactly.
    # ==============================================================

    # Sync types when selection originates from the Outliner.

    replace_once(
        SYNC_CC,
        "  outliner_viewcontext_init(C, &tvc);\n"
        "\n"
        "  const bool sequence_view = space_outliner->outlinevis == SO_SEQUENCE;\n"
        "\n"
        "  sync_types->object = !sequence_view;\n"
        "  sync_types->edit_bone = !sequence_view && "
        "(tvc.ob_edit && tvc.ob_edit->type == OB_ARMATURE);\n"
        "  sync_types->pose_bone = !sequence_view && "
        "(tvc.ob_pose && tvc.ob_pose->mode == OB_MODE_POSE);\n"
        "  sync_types->sequence = sequence_view;\n",
        "  outliner_viewcontext_init(C, &tvc);\n"
        "\n"
        "  const bool sequence_view = "
        "space_outliner->outlinevis == SO_SEQUENCE;\n"
        "  const bool unified_view = "
        "space_outliner->outlinevis == SO_UNIFIED;\n"
        "\n"
        "  sync_types->object = !sequence_view;\n"
        "  sync_types->edit_bone = !sequence_view && "
        "(tvc.ob_edit && tvc.ob_edit->type == OB_ARMATURE);\n"
        "  sync_types->pose_bone = !sequence_view && "
        "(tvc.ob_pose && tvc.ob_pose->mode == OB_MODE_POSE);\n"
        "  sync_types->sequence = sequence_view || unified_view;\n",
    )

    # Sync types when selection originates from the scene/sequencer.

    replace_once(
        SYNC_CC,
        "  outliner_viewcontext_init(C, &tvc);\n"
        "\n"
        "  const bool sequence_view = space_outliner->outlinevis == SO_SEQUENCE;\n"
        "\n"
        "  sync_types->object = !sequence_view &&\n"
        "                       (space_outliner->sync_select_dirty & "
        "WM_OUTLINER_SYNC_SELECT_FROM_OBJECT);\n"
        "  sync_types->edit_bone = !sequence_view && "
        "(tvc.ob_edit && tvc.ob_edit->type == OB_ARMATURE) &&\n"
        "                          (space_outliner->sync_select_dirty &\n"
        "                           WM_OUTLINER_SYNC_SELECT_FROM_EDIT_BONE);\n"
        "  sync_types->pose_bone = !sequence_view && "
        "(tvc.ob_pose && tvc.ob_pose->mode == OB_MODE_POSE) &&\n"
        "                          (space_outliner->sync_select_dirty &\n"
        "                           WM_OUTLINER_SYNC_SELECT_FROM_POSE_BONE);\n"
        "  sync_types->sequence = sequence_view && "
        "(space_outliner->sync_select_dirty &\n"
        "                                           WM_OUTLINER_SYNC_SELECT_FROM_SEQUENCE);\n",
        "  outliner_viewcontext_init(C, &tvc);\n"
        "\n"
        "  const bool sequence_view = "
        "space_outliner->outlinevis == SO_SEQUENCE;\n"
        "  const bool unified_view = "
        "space_outliner->outlinevis == SO_UNIFIED;\n"
        "\n"
        "  sync_types->object = !sequence_view &&\n"
        "                       (space_outliner->sync_select_dirty & "
        "WM_OUTLINER_SYNC_SELECT_FROM_OBJECT);\n"
        "  sync_types->edit_bone = !sequence_view && "
        "(tvc.ob_edit && tvc.ob_edit->type == OB_ARMATURE) &&\n"
        "                          (space_outliner->sync_select_dirty &\n"
        "                           WM_OUTLINER_SYNC_SELECT_FROM_EDIT_BONE);\n"
        "  sync_types->pose_bone = !sequence_view && "
        "(tvc.ob_pose && tvc.ob_pose->mode == OB_MODE_POSE) &&\n"
        "                          (space_outliner->sync_select_dirty &\n"
        "                           WM_OUTLINER_SYNC_SELECT_FROM_POSE_BONE);\n"
        "  sync_types->sequence = (sequence_view || unified_view) &&\n"
        "                         (space_outliner->sync_select_dirty &\n"
        "                          WM_OUTLINER_SYNC_SELECT_FROM_SEQUENCE);\n",
    )

    # In Unified mode object and sequence dirty flags can both be active.
    # Likewise, independent bone dirty flags must not be discarded merely
    # because another selection category was synchronized.

    replace_once(
        SYNC_CC,
        "  else if (sync_types.edit_bone) {\n",
        "  if (sync_types.edit_bone) {\n",
    )

    replace_once(
        SYNC_CC,
        "  else if (sync_types.pose_bone) {\n",
        "  if (sync_types.pose_bone) {\n",
    )

    # ==============================================================
    # 8. RNA enum entry.
    # ==============================================================

    replace_once(
        RNA_CC,
        "      {SO_SEQUENCE,\n",
        "      {SO_UNIFIED,\n"
        "       \"UNIFIED\",\n"
        "       ICON_SEQUENCE,\n"
        "       \"Unified\",\n"
        "       \"Display collections, objects and video sequence strips together\"},\n"
        "      {SO_SEQUENCE,\n",
    )

    # ==============================================================
    # 9. Python Outliner header and menus.
    # ==============================================================

    replace_once(
        OUTLINER_PY,
        "        if display_mode == 'SEQUENCE':\n",
        "        if display_mode in {'SEQUENCE', 'UNIFIED'}:\n",
    )

    replace_once(
        OUTLINER_PY,
        "        if display_mode in {'SCENES', 'VIEW_LAYER', 'LIBRARY_OVERRIDES'}:\n",
        "        if display_mode in "
        "{'SCENES', 'VIEW_LAYER', 'UNIFIED', 'LIBRARY_OVERRIDES'}:\n",
    )

    replace_once(
        OUTLINER_PY,
        "        if display_mode == 'VIEW_LAYER':\n"
        "            layout.operator(\"outliner.collection_new\", "
        "text=\"\", icon='COLLECTION_NEW').nested = True",
        "        if display_mode in {'VIEW_LAYER', 'UNIFIED'}:\n"
        "            layout.operator(\"outliner.collection_new\", "
        "text=\"\", icon='COLLECTION_NEW').nested = True",
    )

    replace_once(
        OUTLINER_PY,
        "        if space.display_mode == 'VIEW_LAYER':\n"
        "            OUTLINER_MT_collection_new.draw_without_context_menu(context, layout)",
        "        if space.display_mode in {'VIEW_LAYER', 'UNIFIED'}:\n"
        "            OUTLINER_MT_collection_new.draw_without_context_menu(context, layout)",
    )

    replace_once(
        OUTLINER_PY,
        "        if space.display_mode != 'VIEW_LAYER':\n"
        "            layout.operator(\"outliner.collection_link\", text=\"Link to Scene\")",
        "        if space.display_mode not in {'VIEW_LAYER', 'UNIFIED'}:\n"
        "            layout.operator(\"outliner.collection_link\", text=\"Link to Scene\")",
    )

    replace_once(
        OUTLINER_PY,
        "        if space.display_mode == 'VIEW_LAYER':\n"
        "            layout.separator()\n"
        "            layout.menu(\"OUTLINER_MT_collection_view_layer\", icon='RENDERLAYERS')",
        "        if space.display_mode in {'VIEW_LAYER', 'UNIFIED'}:\n"
        "            layout.separator()\n"
        "            layout.menu(\"OUTLINER_MT_collection_view_layer\", icon='RENDERLAYERS')",
    )

    replace_once(
        OUTLINER_PY,
        "        if not (space.display_mode == 'VIEW_LAYER' and not space.use_filter_collection):\n",
        "        if not (space.display_mode in {'VIEW_LAYER', 'UNIFIED'} and not space.use_filter_collection):\n",
    )

    replace_once(
        OUTLINER_PY,
        "        if display_mode == 'VIEW_LAYER':\n"
        "            layout.label(text=\"Restriction Toggles\")",
        "        if display_mode in {'VIEW_LAYER', 'UNIFIED'}:\n"
        "            layout.label(text=\"Restriction Toggles\")",
    )

    replace_once(
        OUTLINER_PY,
        "        if display_mode != 'VIEW_LAYER':\n"
        "            return\n",
        "        if display_mode not in {'VIEW_LAYER', 'UNIFIED'}:\n"
        "            return\n",
    )

    # ==============================================================
    # 10. Pre-write validation summary.
    #
    # All anchors have now been validated.
    # No source file has been written yet.
    # ==============================================================

    if len(buffers) != len(TARGETS):
        fail(
            "Internal error: not all eight target files were loaded. "
            f"Loaded {len(buffers)} of {len(TARGETS)}."
        )

    print("Preflight successful.")
    print("Validated replacements:", replacement_count)
    print("Validated target files:", len(buffers))

    # ==============================================================
    # 11. Write all modified source files.
    # ==============================================================

    for path, content in buffers.items():

        output = content.replace(
            "\n",
            line_endings[path].decode("ascii"),
        )

        (ROOT / path).write_bytes(
            output.encode("utf-8")
        )

    # ==============================================================
    # 12. Check resulting source diff.
    # ==============================================================

    check = git(
        "diff",
        "--check",
        "--",
        *TARGETS,
    )

    if check.returncode:
        fail(
            "git diff --check failed:\n"
            + check.stdout
            + check.stderr
        )

    diff = git(
        "diff",
        "--no-ext-diff",
        "--no-color",
        "--",
        *TARGETS,
    )

    if diff.returncode:
        fail(
            "git diff failed:\n"
            + diff.stderr
        )

    if not diff.stdout.strip():
        fail("No source changes were generated.")

    # ==============================================================
    # 13. Write patch artifact.
    # ==============================================================

    header = (
        "From: GPT code review\n"
        "Subject: [PATCH 0070] Add unified native Outliner display mode\n"
        "\n"
        "Add a native Outliner mode combining the View Layer collection "
        "and object hierarchy with Video Sequencer strips.\n"
        "\n"
        "Reuse the existing Sequencer duplicate-strip grouping algorithm "
        "and enable object, bone and sequence selection synchronization, "
        "filtering, and corresponding Outliner UI controls.\n"
        "\n"
    )

    PATCH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with PATCH.open(
        "w",
        encoding="utf-8",
        newline="\n",
    ) as handle:

        handle.write(header)
        handle.write(diff.stdout)

    # ==============================================================
    # 14. Report.
    # ==============================================================

    print()
    print("SUCCESS")
    print("Generated:", PATCH.relative_to(ROOT))
    print("Modified source files:", len(buffers))
    print("Validated replacements:", replacement_count)
    print("Patch bytes:", PATCH.stat().st_size)
    print()
    print("Next step: inspect the patch and submit it to CI.")


if __name__ == "__main__":

    try:
        main()

    except Exception as exc:

        print(
            "ERROR:",
            exc,
            file=sys.stderr,
        )

        sys.exit(1)
