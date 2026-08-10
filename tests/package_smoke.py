"""配布パッケージから標準設定を読み込めることを確認する。"""

from importlib.resources import files

from earth_invasion.configuration import load_application_config

normal_config = load_application_config("normal")
test_config = load_application_config("test")

assert normal_config.gameplay.weapon.beam_speed_pixels_per_second == 600.0
assert normal_config.gameplay.score_rewards.clear_bonus == 2000
assert normal_config.gameplay.chaser.spawn_interval_seconds == 1.1
assert normal_config.gameplay.shooter.shot_interval_seconds == 1.2
assert normal_config.gameplay.boss.max_health == 12
assert normal_config.gameplay.boss.shot_interval_seconds == 0.85
assert normal_config.gameplay.audio.music_volume == 0.0
assert normal_config.gameplay.audio.sound_effect_volume == 0.0
assert test_config.stage.duration_seconds_for("meteor") == 2.0
assert test_config.stage.duration_seconds_for("chaser") == 2.0
assert test_config.stage.duration_seconds_for("shooter") == 2.0
assert test_config.gameplay.boss.max_health == 1
assert files("earth_invasion.assets").joinpath("ufo003.png").read_bytes().startswith(b"\x89PNG")
assert files("earth_invasion.assets").joinpath("meteo2.png").read_bytes().startswith(b"\x89PNG")
assert files("earth_invasion.assets").joinpath("chaser.png").read_bytes().startswith(b"\x89PNG")
assert files("earth_invasion.assets").joinpath("shooter.png").read_bytes().startswith(b"\x89PNG")
assert files("earth_invasion.assets").joinpath("boss.png").read_bytes().startswith(b"\x89PNG")
assert files("earth_invasion.assets").joinpath("background.png").read_bytes().startswith(b"\x89PNG")
for music_file in (
    "music/bright_title.ogg",
    "music/cheerful_invasion.ogg",
    "music/defense_boss.ogg",
):
    assert files("earth_invasion.assets").joinpath(music_file).read_bytes().startswith(b"OggS")

print("配布パッケージから標準設定、画像、BGMを読み込めました")
