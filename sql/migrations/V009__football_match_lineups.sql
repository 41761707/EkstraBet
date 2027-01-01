-- Formacja, zawodnicy składu i zmiany rozegranego meczu piłkarskiego.
CREATE TABLE `football_match_lineups` (
  `id` int NOT NULL AUTO_INCREMENT,
  `match_id` int NOT NULL,
  `team_id` int NOT NULL,
  `formation` varchar(16) DEFAULT NULL,
  `source` varchar(16) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_football_match_lineups_match_team` (`match_id`, `team_id`),
  KEY `fk_fml_team` (`team_id`),
  CONSTRAINT `fk_fml_match`
    FOREIGN KEY (`match_id`) REFERENCES `matches` (`id`),
  CONSTRAINT `fk_fml_team`
    FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_polish_ci;
CREATE TABLE `football_match_lineup_players` (
  `id` int NOT NULL AUTO_INCREMENT,
  `match_id` int NOT NULL,
  `team_id` int NOT NULL,
  `player_id` int DEFAULT NULL,
  `flash_id` varchar(20) DEFAULT NULL,
  `flash_name` varchar(80) NOT NULL,
  `shirt_number` int DEFAULT NULL,
  `is_starter` tinyint NOT NULL,
  `is_goalkeeper` tinyint NOT NULL,
  `line_index` int DEFAULT NULL,
  `slot_index` int DEFAULT NULL,
  `came_on` tinyint NOT NULL,
  `minute_on` int DEFAULT NULL,
  `minute_off` int DEFAULT NULL,
  `replaced_flash_id` varchar(20) DEFAULT NULL,
  `replaced_player_id` int DEFAULT NULL,
  `position` varchar(16) DEFAULT NULL,
  `minutes_played` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_fmlp_match_team_flash_name` (
    `match_id`, `team_id`, `flash_name`),
  KEY `idx_fmlp_match_starter` (`match_id`, `is_starter`),
  KEY `idx_fmlp_player` (`player_id`),
  KEY `fk_fmlp_team` (`team_id`),
  KEY `fk_fmlp_replaced_player` (`replaced_player_id`),
  CONSTRAINT `fk_fmlp_match`
    FOREIGN KEY (`match_id`) REFERENCES `matches` (`id`),
  CONSTRAINT `fk_fmlp_team`
    FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`),
  CONSTRAINT `fk_fmlp_player`
    FOREIGN KEY (`player_id`) REFERENCES `players` (`id`),
  CONSTRAINT `fk_fmlp_replaced_player`
    FOREIGN KEY (`replaced_player_id`) REFERENCES `players` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_polish_ci;
CREATE TABLE `football_match_substitutions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `match_id` int NOT NULL,
  `team_id` int NOT NULL,
  `minute` int DEFAULT NULL,
  `player_on_flash_id` varchar(20) DEFAULT NULL,
  `player_off_flash_id` varchar(20) DEFAULT NULL,
  `player_on_id` int DEFAULT NULL,
  `player_off_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_fms_match_team` (`match_id`, `team_id`),
  KEY `fk_fms_team` (`team_id`),
  KEY `fk_fms_player_on` (`player_on_id`),
  KEY `fk_fms_player_off` (`player_off_id`),
  CONSTRAINT `fk_fms_match`
    FOREIGN KEY (`match_id`) REFERENCES `matches` (`id`),
  CONSTRAINT `fk_fms_team`
    FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`),
  CONSTRAINT `fk_fms_player_on`
    FOREIGN KEY (`player_on_id`) REFERENCES `players` (`id`),
  CONSTRAINT `fk_fms_player_off`
    FOREIGN KEY (`player_off_id`) REFERENCES `players` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_polish_ci;
