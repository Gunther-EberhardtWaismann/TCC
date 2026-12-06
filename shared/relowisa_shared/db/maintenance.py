from . import config, server


def database_size(engine, path=None):
    conn = engine.connect(path)
    try:
        row = conn.execute("SELECT COALESCE(SUM(data_length + index_length), 0) FROM information_schema.tables "
                           "WHERE table_schema = DATABASE()").fetchone()
        return int(row[0] or 0)
    finally:
        conn.close()


def database_exists_for(path):
    return server.database_exists(config.database_for(path))


def drop_database_of(engine, path):
    if not config.per_file_databases():
        return
    database = config.database_for(path)
    engine.pool.discard(database)
    engine.ensured.forget(database)
    server.drop_database(database)


def copy_database(engine, source, path=None):
    target = config.database_for(path)
    if target == source:
        return 0
    conn = engine.connect(path)
    try:
        names = [r[0] for r in conn.run_raw("SELECT table_name FROM information_schema.tables WHERE table_schema = %s "
                                            "AND table_type = 'BASE TABLE' ORDER BY table_name", (source,))[1]]
        conn.run_raw("SET FOREIGN_KEY_CHECKS = 0", ())
        for name in names:
            conn.run_raw("DROP TABLE IF EXISTS `%s`.`%s`" % (target, name), ())
            conn.run_raw("CREATE TABLE `%s`.`%s` LIKE `%s`.`%s`" % (target, name, source, name), ())
            conn.run_raw("INSERT INTO `%s`.`%s` SELECT * FROM `%s`.`%s`" % (target, name, source, name), ())
        conn.run_raw("SET FOREIGN_KEY_CHECKS = 1", ())
        conn.mark_written(names)
        conn.commit()
    finally:
        conn.close()
    engine.ensured.forget(target)
    return len(names)


def copy_tables(engine, source, names, path=None):
    target = config.database_for(path)
    if target == source:
        return 0
    conn = engine.connect(path)
    try:
        present = {r[0] for r in conn.run_raw("SELECT table_name FROM information_schema.tables WHERE table_schema = %s "
                                              "AND table_type = 'BASE TABLE'", (source,))[1]}
        chosen = [n for n in names if n in present]
        conn.run_raw("SET FOREIGN_KEY_CHECKS = 0", ())
        for name in chosen:
            conn.run_raw("DROP TABLE IF EXISTS `%s`.`%s`" % (target, name), ())
            conn.run_raw("CREATE TABLE `%s`.`%s` LIKE `%s`.`%s`" % (target, name, source, name), ())
            conn.run_raw("INSERT INTO `%s`.`%s` SELECT * FROM `%s`.`%s`" % (target, name, source, name), ())
        conn.run_raw("SET FOREIGN_KEY_CHECKS = 1", ())
        conn.mark_written(chosen)
        conn.commit()
    finally:
        conn.close()
    engine.ensured.forget(target)
    return len(chosen)


def close_pools(engine):
    engine.pool.close_all()
