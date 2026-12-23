"""Check source page assignments before cropping or augmentation."""


def validate(rows):
    """Reject project families that cross partitions."""
    projects = {}
    for row in rows:
        project, split = row["project_id"], row["split"]
        if projects.setdefault(project, split) != split:
            raise ValueError(f"project_id {project} crosses splits")
