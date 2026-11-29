-- Raycipy-Emulator Database Schema (MariaDB / MySQL)
CREATE DATABASE IF NOT EXISTS `raycity_db` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `raycity_db`;

-- Accounts table
CREATE TABLE IF NOT EXISTS `accounts` (
    `account_id` INT NOT NULL AUTO_INCREMENT,
    `username` VARCHAR(64) NOT NULL UNIQUE,
    `password` VARCHAR(64) NOT NULL,
    `selected_char_id` INT NOT NULL DEFAULT 0,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`account_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Characters table
CREATE TABLE IF NOT EXISTS `characters` (
    `char_id` INT NOT NULL AUTO_INCREMENT,
    `account_id` INT NOT NULL,
    `name` VARCHAR(64) NOT NULL UNIQUE,
    `gender` INT NOT NULL DEFAULT 0,
    `combo` INT NOT NULL DEFAULT 0,
    `unk_value` INT NOT NULL DEFAULT 0,
    `level` INT NOT NULL DEFAULT 60,
    `exp` INT NOT NULL DEFAULT 0,
    `money` BIGINT NOT NULL DEFAULT 2147483647,
    `mileage` INT NOT NULL DEFAULT 0,
    `town_id` INT NOT NULL DEFAULT 4097,
    `rp` INT NOT NULL DEFAULT 100,
    `max_sp` INT NOT NULL DEFAULT 0,
    `inventory_slots` INT NOT NULL DEFAULT 30,
    `selected_car_id` INT NOT NULL DEFAULT 0,
    `last_x` FLOAT NOT NULL DEFAULT 0.0,
    `last_y` FLOAT NOT NULL DEFAULT 0.0,
    `last_z` FLOAT NOT NULL DEFAULT 0.0,
    `last_heading` FLOAT NOT NULL DEFAULT 0.0,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`char_id`),
    CONSTRAINT `fk_characters_account` FOREIGN KEY (`account_id`) REFERENCES `accounts` (`account_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Cars table
CREATE TABLE IF NOT EXISTS `cars` (
    `car_id` INT NOT NULL AUTO_INCREMENT,
    `char_id` INT NOT NULL,
    `model_id` INT NOT NULL DEFAULT 29,
    `name` VARCHAR(64) NOT NULL DEFAULT '무르시엘라고',
    `level` INT NOT NULL DEFAULT 200,
    `unk` INT NOT NULL DEFAULT 0,
    `endurance` INT NOT NULL DEFAULT 1000,
    `max_endurance` INT NOT NULL DEFAULT 1000,
    `exp` INT NOT NULL DEFAULT 0,
    `fuel` INT NOT NULL DEFAULT 100,
    `max_fuel` INT NOT NULL DEFAULT 100,
    `mileage` INT NOT NULL DEFAULT 0,
    PRIMARY KEY (`car_id`),
    CONSTRAINT `fk_cars_character` FOREIGN KEY (`char_id`) REFERENCES `characters` (`char_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Inventory items table
CREATE TABLE IF NOT EXISTS `inventory_items` (
    `id` INT NOT NULL AUTO_INCREMENT,
    `char_id` INT NOT NULL,
    `owner_id` INT NOT NULL DEFAULT 0,
    `slot` INT NOT NULL DEFAULT 0,
    `item_id` INT NOT NULL,
    `count` INT NOT NULL DEFAULT 1,
    `expire_time` INT NOT NULL DEFAULT 73051,
    PRIMARY KEY (`id`),
    KEY `idx_char_slot` (`char_id`, `slot`),
    CONSTRAINT `fk_inventory_character` FOREIGN KEY (`char_id`) REFERENCES `characters` (`char_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Default test account (if not exists)
INSERT IGNORE INTO `accounts` (`account_id`, `username`, `password`, `selected_char_id`)
VALUES (1, 'test', 'test123', 1);

INSERT IGNORE INTO `characters` (
    `char_id`, `account_id`, `name`, `gender`, `combo`, `unk_value`, `level`, `exp`, `money`,
    `mileage`, `town_id`, `rp`, `max_sp`, `inventory_slots`, `selected_car_id`,
    `last_x`, `last_y`, `last_z`, `last_heading`
) VALUES (
    1, 1, 'DriverTest', 0, 0, 0, 60, 0, 2147483647,
    0, 4097, 100, 0, 30, 100,
    0.0, 0.0, 0.0, 0.0
);

INSERT IGNORE INTO `cars` (
    `car_id`, `char_id`, `model_id`, `name`, `level`, `unk`, `endurance`, `max_endurance`,
    `exp`, `fuel`, `max_fuel`, `mileage`
) VALUES (
    100, 1, 29, '무르시엘라고', 200, 0, 1000, 1000,
    0, 100, 100, 0
);
