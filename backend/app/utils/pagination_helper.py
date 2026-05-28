from sqlmodel import SQLModel


def build_sort_order(model: SQLModel, order_by: list[str]):
    res = []
    for order in order_by:
        reverse = False
        if order[0] == "-":
            order = order[1:]
            reverse = True
        column = getattr(model, order)
        if not column:
            continue
        actual_order = column.desc() if reverse else column.asc()
        res.append(actual_order)
    return res
