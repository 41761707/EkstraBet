-- Kolumny Flashscore na boxscore Opta, kolejka niedopasowań i aliasy nazw.
ALTER TABLE `football_player_stats`
  ADD COLUMN `flashscore_rating` float DEFAULT NULL,
  ADD COLUMN `minutes_played` int DEFAULT NULL,
  ADD COLUMN `position` varchar(16) DEFAULT NULL,
  ADD COLUMN `xg` float DEFAULT NULL,
  ADD COLUMN `xgot` float DEFAULT NULL,
  ADD COLUMN `xa` float DEFAULT NULL,
  ADD COLUMN `touches` int DEFAULT NULL,
  ADD COLUMN `touches_opp_box` int DEFAULT NULL,
  ADD COLUMN `passes_accurate` int DEFAULT NULL,
  ADD COLUMN `passes_attempted` int DEFAULT NULL,
  ADD COLUMN `key_passes` int DEFAULT NULL,
  ADD COLUMN `big_chances_created` int DEFAULT NULL,
  ADD COLUMN `big_chances_missed` int DEFAULT NULL,
  ADD COLUMN `dribbles_won` int DEFAULT NULL,
  ADD COLUMN `dribbles_attempted` int DEFAULT NULL,
  ADD COLUMN `duels_won` int DEFAULT NULL,
  ADD COLUMN `duels_total` int DEFAULT NULL,
  ADD COLUMN `aerial_duels_won` int DEFAULT NULL,
  ADD COLUMN `aerial_duels_total` int DEFAULT NULL,
  ADD COLUMN `interceptions` int DEFAULT NULL,
  ADD COLUMN `clearances` int DEFAULT NULL,
  ADD COLUMN `goals_prevented` float DEFAULT NULL,
  ADD COLUMN `xgot_faced` float DEFAULT NULL;
CREATE TABLE `football_player_flash_unmatched` (
  `id` int NOT NULL AUTO_INCREMENT,
  `match_id` int NOT NULL,
  `team_id` int NOT NULL,
  `flash_name` varchar(80) NOT NULL,
  `flash_id` varchar(20) DEFAULT NULL,
  `shirt_number` int DEFAULT NULL,
  `position` varchar(32) DEFAULT NULL,
  `candidate_player_ids` varchar(128) DEFAULT NULL,
  `reason` varchar(64) NOT NULL,
  `resolved_player_id` int DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_fp_flash_unmatched_match_team_name` (
    `match_id`, `team_id`, `flash_name`),
  KEY `idx_fp_flash_unmatched_match_team` (`match_id`, `team_id`),
  KEY `fk_fpfu_team` (`team_id`),
  KEY `fk_fpfu_resolved_player` (`resolved_player_id`),
  CONSTRAINT `fk_fpfu_match`
    FOREIGN KEY (`match_id`) REFERENCES `matches` (`id`),
  CONSTRAINT `fk_fpfu_team`
    FOREIGN KEY (`team_id`) REFERENCES `teams` (`id`),
  CONSTRAINT `fk_fpfu_resolved_player`
    FOREIGN KEY (`resolved_player_id`) REFERENCES `players` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_polish_ci;
CREATE TABLE `football_player_name_aliases` (
  `id` int NOT NULL AUTO_INCREMENT,
  `player_id` int NOT NULL,
  `source` varchar(16) NOT NULL,
  `alias_key` varchar(80) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_football_player_name_aliases_source_key` (
    `source`, `alias_key`),
  KEY `fk_fpna_player` (`player_id`),
  CONSTRAINT `fk_fpna_player`
    FOREIGN KEY (`player_id`) REFERENCES `players` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_polish_ci;
