CREATE DATABASE IF NOT EXISTS relowisa_identity CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;
CREATE DATABASE IF NOT EXISTS relowisa_activity CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;
CREATE DATABASE IF NOT EXISTS relowisa_production CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;
CREATE DATABASE IF NOT EXISTS relowisa_planning CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;
GRANT ALL PRIVILEGES ON relowisa_identity.* TO 'relowisa'@'%';
GRANT ALL PRIVILEGES ON relowisa_activity.* TO 'relowisa'@'%';
GRANT ALL PRIVILEGES ON relowisa_production.* TO 'relowisa'@'%';
GRANT ALL PRIVILEGES ON relowisa_planning.* TO 'relowisa'@'%';
FLUSH PRIVILEGES;
