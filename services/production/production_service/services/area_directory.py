from ..repositories import areas_repository


def header_defaults(conn, machine):
    area = areas_repository.of_machine(conn, machine["id"])
    process = area["name"] if area else (machine.get("description") or machine.get("code") or "")
    return {"process": process, "area": area}
