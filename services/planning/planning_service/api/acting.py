from relowisa_shared.web import context


def minute():
    return context.actor().now().strftime("%Y-%m-%d %H:%M")
