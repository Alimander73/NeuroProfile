"""The samples behind a recording, and the header's claims about them.

Story #58 of PRD-002: requirement `RF-1`, `RNF-2` to `RNF-4`, criterion `CA-7`, and `PRD-001`'s
`CA-5`, which this is the first module to put under pressure.

The fixture writes a **real BrainVision triplet** into `tmp_path` — header, markers and a binary of
known values — and the expected samples are **computed here**, never pasted: `RNF-5` asks for
fixtures that are built rather than mocked, and a number pasted into a test is a number nobody can
re-derive. MNE reads what this fixture writes, which is the point: if the triplet were wrong, these
tests would fail rather than pass against a mock.

The values are chosen so that every one is distinguishable: channel `c`, sample `i` holds
`c * 1000 + i` microvolts, so a transposed read, an off-by-one channel or a wrong stride all come
out as the wrong number rather than as plausible noise.
"""

from __future__ import annotations

import struct
from collections.abc import Mapping
from pathlib import Path, PurePosixPath

import numpy as np
import pytest

from neuroprofile.data.brainvision import (
    DS003_BRAINVISION,
    NOT_DECLARED,
    VOLTS,
    BinaryShape,
    Samples,
    SamplesError,
    header_declarations,
    read_samples,
)
from neuroprofile.data.recordings import Channel, Recording

NAMES = ("Pz", "Fz", "Cz")
RATE_HZ = 250.0
SAMPLES = 10
MICROVOLTS_PER_VOLT = 1e-6


def microvolts(channel: int, sample: int) -> float:
    """What the fixture writes, as the file stores it."""
    return float(channel * 1000 + sample)


def expected_volts(channels: int = len(NAMES), samples: int = SAMPLES) -> np.ndarray:
    """What `read_samples` must return: the same values in SI, computed and not pasted."""
    return np.array(
        [[microvolts(c, i) * MICROVOLTS_PER_VOLT for i in range(samples)] for c in range(channels)],
        dtype=np.float64,
    )


def triplet(
    tmp_path: Path,
    *,
    names: tuple[str, ...] = NAMES,
    units: tuple[str, ...] | None = None,
    declared_channels: int | None = None,
    binary_channels: int | None = None,
    samples: int = SAMPLES,
    interval_us: float = 1_000_000.0 / RATE_HZ,
    data_format: str = "BINARY",
    orientation: str = "MULTIPLEXED",
    binary_format: str = "IEEE_FLOAT_32",
    data_file: str | None = None,
    write_binary: bool = True,
    binary_bytes: bytes | None = None,
    header_lines: tuple[str, ...] | None = None,
) -> Path:
    """Write a BrainVision triplet and return the header, in `DS-003`'s own shape."""
    stem = "sub-001_task-arithmetic_eeg"
    header = tmp_path / f"{stem}.vhdr"
    binary_name = data_file if data_file is not None else f"{stem}.eeg"

    if header_lines is not None:
        header.write_text("\n".join(header_lines) + "\n", encoding="utf-8")
    else:
        channels = declared_channels if declared_channels is not None else len(names)
        lines = [
            "Brain Vision Data Exchange Header File Version 1.0",
            "; Written by tests/test_brainvision.py, in DS-003's own shape",
            "",
            "[Common Infos]",
            "Codepage=UTF-8",
            f"DataFile={binary_name}",
            f"MarkerFile={stem}.vmrk",
            f"DataFormat={data_format}",
            "; Data orientation: MULTIPLEXED=ch1,pt1, ch2,pt1 ...",
            f"DataOrientation={orientation}",
            f"NumberOfChannels={channels}",
            "; Sampling interval in microseconds",
            f"SamplingInterval={interval_us}",
            "",
            "[Binary Infos]",
            f"BinaryFormat={binary_format}",
            "",
            "[Channel Infos]",
            "; Each entry: Ch<Channel number>=<Name>,<Reference>,<Resolution>,<Unit>",
        ]
        written = units if units is not None else tuple("µV" for _ in names)
        lines += [
            f"Ch{index + 1}={name},,1.0,{unit}"
            for index, (name, unit) in enumerate(zip(names, written, strict=True))
        ]
        header.write_text("\n".join(lines) + "\n", encoding="utf-8")

    (tmp_path / f"{stem}.vmrk").write_text(
        "\n".join(
            [
                "Brain Vision Data Exchange Marker File, Version 1.0",
                "",
                "[Common Infos]",
                "Codepage=UTF-8",
                f"DataFile={binary_name}",
                "",
                "[Marker Infos]",
                "Mk1=New Segment,,1,1,0,00000000000000000000",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    if write_binary:
        target = tmp_path / PurePosixPath(binary_name).name
        if binary_bytes is not None:
            target.write_bytes(binary_bytes)
        else:
            written_channels = binary_channels if binary_channels is not None else len(names)
            interleaved = [
                microvolts(channel, sample)
                for sample in range(samples)
                for channel in range(written_channels)
            ]
            target.write_bytes(struct.pack(f"<{len(interleaved)}f", *interleaved))
    return header


def recording(
    *,
    names: tuple[str, ...] = NAMES,
    rate_hz: float = RATE_HZ,
    header_name: str = "sub-001_task-arithmetic_eeg.vhdr",
) -> Recording:
    """A `Recording` as `read_recordings` builds it, with `channels.tsv`'s answer to "19 or 24?"."""
    extra: Mapping[str, str | None] = {}
    return Recording(
        participant="sub-001",
        session=None,
        task="arithmetic",
        path=PurePosixPath(header_name),
        sidecar=PurePosixPath("sub-001_task-arithmetic_eeg.json"),
        channels_table=PurePosixPath("sub-001_task-arithmetic_channels.tsv"),
        events_table=PurePosixPath("sub-001_task-arithmetic_events.tsv"),
        sampling_frequency_hz=rate_hz,
        reference="linked ears",
        channels=tuple(Channel(name=name, type="EEG", units="µV", extra=extra) for name in names),
    )


def refused(tmp_path: Path, **written: object) -> tuple[str, ...]:
    triplet(tmp_path, **written)  # type: ignore[arg-type]
    names: tuple[str, ...] = written.get("names", NAMES)  # type: ignore[assignment]
    with pytest.raises(SamplesError) as raised:
        read_samples(tmp_path, recording(names=names))
    return raised.value.problems


def mentioning(problems: tuple[str, ...], needle: str) -> bool:
    return any(needle in problem for problem in problems)


# --- the samples arrive, as an array, with what is needed to read them ---------------------


def test_the_samples_are_the_values_the_binary_holds(tmp_path: Path) -> None:
    """Requirement `RF-1`. The expected array is computed in this test, not pasted into it."""
    triplet(tmp_path)
    samples = read_samples(tmp_path, recording())
    assert isinstance(samples, Samples)
    assert samples.data.shape == (len(NAMES), SAMPLES)
    np.testing.assert_allclose(samples.data, expected_volts(), rtol=0, atol=1e-18)


def test_the_array_is_a_numpy_array_and_not_an_mne_object(tmp_path: Path) -> None:
    """`ADR-0006`: the samples leave MNE immediately, and the array is what travels."""
    triplet(tmp_path)
    samples = read_samples(tmp_path, recording())
    assert type(samples.data) is np.ndarray
    assert samples.data.dtype == np.float64
    assert not hasattr(samples.data, "info"), "an MNE object crossed the boundary"
    assert "mne" not in type(samples.data).__module__


def test_the_channel_names_and_the_rate_travel_with_the_signal(tmp_path: Path) -> None:
    triplet(tmp_path)
    samples = read_samples(tmp_path, recording())
    assert samples.channel_names == NAMES
    assert samples.sampling_frequency_hz == RATE_HZ
    assert samples.n_channels == 3
    assert samples.n_samples == SAMPLES
    assert samples.duration_s == SAMPLES / RATE_HZ


def test_the_unit_is_stated_per_channel_and_a_microvolt_channel_becomes_volts(
    tmp_path: Path,
) -> None:
    """The file stores microvolts and MNE returns SI. A module that changes the unit of a
    measurement without saying so is wrong by a factor of a million, quietly."""
    triplet(tmp_path)
    samples = read_samples(tmp_path, recording())
    assert samples.channel_units == (VOLTS, VOLTS, VOLTS)
    assert samples.one_unit() == VOLTS
    assert samples.unit_of("Cz") == VOLTS
    assert samples.data.max() == pytest.approx(microvolts(2, 9) * MICROVOLTS_PER_VOLT)


@pytest.mark.parametrize("spelling", ["\u00b5V", "\u03bcV", "uV"], ids=["micro", "mu", "ascii"])
def test_every_spelling_of_microvolt_is_read(tmp_path: Path, spelling: str) -> None:
    """U+00B5 and U+03BC look identical and are different codepoints. `DS-003` writes U+00B5."""
    triplet(tmp_path, units=(spelling,) * len(NAMES))
    assert read_samples(tmp_path, recording()).channel_units == (VOLTS, VOLTS, VOLTS)


def test_a_channel_with_no_declared_unit_is_not_claimed_to_be_volts(tmp_path: Path) -> None:
    """`DS-003`'s own shape, measured 2026-12-13: 19 EEG channels in µV and five (`D1` ECG,
    `D2`-`D5` MISC) declaring `n/a`, which MNE does not convert. Saying `V` for all of them was a
    claim about channels that do not have it, and story `#61` removed it."""
    triplet(tmp_path, units=("µV", "µV", NOT_DECLARED))
    samples = read_samples(tmp_path, recording())
    assert samples.channel_units == (VOLTS, VOLTS, NOT_DECLARED)
    assert samples.unit_of("Cz") == NOT_DECLARED
    assert "in V, n/a" in str(samples)
    with pytest.raises(SamplesError, match="has no single unit"):
        samples.one_unit()


def test_a_unit_this_reader_has_not_been_checked_against_is_refused(tmp_path: Path) -> None:
    problems = refused(tmp_path, units=("µV", "mV", "µV"))
    assert mentioning(problems, "channel 2 declares its unit as 'mV'")
    assert mentioning(problems, "would be a guess about a factor")


def test_a_channel_table_shorter_than_the_header_claims_is_refused(tmp_path: Path) -> None:
    """The case MNE refuses by itself, kept because the message should be ours and specific."""
    problems = refused(tmp_path, declared_channels=4)
    assert mentioning(problems, "has 3 Ch rows")


def test_a_channel_is_addressable_by_the_name_the_file_gives_it(tmp_path: Path) -> None:
    triplet(tmp_path)
    samples = read_samples(tmp_path, recording())
    np.testing.assert_allclose(samples.channel("Cz"), expected_volts()[2], rtol=0, atol=1e-18)
    with pytest.raises(KeyError, match="Oz"):
        samples.channel("Oz")


def test_the_signal_prints_what_it_is(tmp_path: Path) -> None:
    triplet(tmp_path)
    assert str(read_samples(tmp_path, recording())) == (
        "3 channels x 10 samples at 250 Hz (0.040 s) in V"
    )


def test_reading_twice_gives_the_same_array(tmp_path: Path) -> None:
    """`RNF-6` in the part this story can assert: no state, no cache, same bytes, same array."""
    triplet(tmp_path)
    first = read_samples(tmp_path, recording())
    second = read_samples(tmp_path, recording())
    np.testing.assert_array_equal(first.data, second.data)


# --- the header's claims, checked instead of believed --------------------------------------


def test_a_header_declaring_more_channels_than_the_binary_holds_is_refused(
    tmp_path: Path,
) -> None:
    """The expensive one: read anyway, and every sample lands in the wrong channel.

    The header is **internally consistent** here — four channel rows and `NumberOfChannels=4` — and
    only the binary disagrees, with three channels' worth of samples in it. That is the case MNE
    cannot catch from the header alone, and it is why the size check exists.
    """
    problems = refused(tmp_path, names=(*NAMES, "Oz"), binary_channels=3)
    assert mentioning(problems, "not a whole number of samples")
    assert mentioning(problems, "4 channels x 4 bytes")
    assert mentioning(problems, "every sample in the wrong channel")


def test_a_rate_that_contradicts_the_sidecar_is_refused(tmp_path: Path) -> None:
    """One fact declared in two places must agree. `PRD-001` read the sidecar; this reads the
    header; every window this project cuts is counted in samples."""
    problems = refused(tmp_path, interval_us=2000.0)
    assert mentioning(problems, "is 500 Hz and the sidecar declares 250 Hz")
    assert mentioning(problems, "the wrong rate is the wrong seconds")


def test_channel_names_that_disagree_with_channels_tsv_are_refused(tmp_path: Path) -> None:
    triplet(tmp_path, names=("Pz", "Fz", "Oz"))
    with pytest.raises(SamplesError, match="channels.tsv disagree") as raised:
        read_samples(tmp_path, recording())
    assert mentioning(raised.value.problems, "not in channels.tsv: ['Oz']")
    assert mentioning(raised.value.problems, "missing from the header: ['Cz']")


def test_the_same_names_in_another_order_are_refused(tmp_path: Path) -> None:
    """Order is not cosmetic: row `n` of the array is channel `n` of this list."""
    triplet(tmp_path, names=("Fz", "Pz", "Cz"))
    with pytest.raises(SamplesError, match="the same names in a different order"):
        read_samples(tmp_path, recording())


def test_a_variant_this_reader_has_not_been_checked_against_is_refused(tmp_path: Path) -> None:
    problems = refused(tmp_path, binary_format="INT_16")
    assert mentioning(problems, "BinaryFormat is 'INT_16' and 'IEEE_FLOAT_32' was declared")
    assert mentioning(problems, "reads another rather than guessing")
    assert mentioning(problems, "pybv 0.7.6")


def test_a_non_multiplexed_orientation_is_refused(tmp_path: Path) -> None:
    assert mentioning(
        refused(tmp_path, orientation="VECTORIZED"), "DataOrientation is 'VECTORIZED'"
    )


def test_an_ascii_data_format_is_refused(tmp_path: Path) -> None:
    assert mentioning(refused(tmp_path, data_format="ASCII"), "DataFormat is 'ASCII'")


def test_a_data_file_that_points_elsewhere_is_refused(tmp_path: Path) -> None:
    """A header is data from outside this repository. This reader builds no path out of it."""
    problems = refused(tmp_path, data_file="../secrets/other.eeg")
    assert mentioning(problems, "not a plain file name beside the header")
    assert mentioning(problems, "builds no path out of it")


def test_an_absolute_data_file_is_refused(tmp_path: Path) -> None:
    assert mentioning(refused(tmp_path, data_file="/etc/passwd"), "not a plain file name")


def test_a_missing_binary_is_refused_by_name(tmp_path: Path) -> None:
    problems = refused(tmp_path, write_binary=False)
    assert mentioning(problems, "as its binary and that file is not beside it")
    assert mentioning(problems, "all three have to be present")


def test_an_empty_binary_is_refused(tmp_path: Path) -> None:
    problems = refused(tmp_path, binary_bytes=b"")
    assert mentioning(problems, "is empty, so there is no signal behind this header")


def test_a_header_with_no_declarations_is_refused_once_per_missing_claim(
    tmp_path: Path,
) -> None:
    """Every problem at once: a refusal that names one defect per run turns one fix into five."""
    problems = refused(
        tmp_path,
        header_lines=(
            "Brain Vision Data Exchange Header File Version 1.0",
            "[Common Infos]",
            "Codepage=UTF-8",
        ),
    )
    assert len(problems) >= 5
    for claim in ("DataFormat", "DataOrientation", "BinaryFormat", "NumberOfChannels", "DataFile"):
        assert mentioning(problems, claim), f"{claim} was not named"


def test_a_sampling_interval_that_is_not_a_number_is_refused(tmp_path: Path) -> None:
    assert mentioning(refused(tmp_path, interval_us="fast"), "not a number of microseconds")


def test_a_recording_that_is_not_a_brainvision_header_is_refused(tmp_path: Path) -> None:
    triplet(tmp_path)
    with pytest.raises(SamplesError, match="is not a .vhdr header"):
        read_samples(tmp_path, recording(header_name="sub-001_task-arithmetic_eeg.eeg"))


def test_an_absent_recording_says_so_rather_than_crashing(tmp_path: Path) -> None:
    """Criterion `CA-7`: the suite runs with `data/raw/` absent, and so must this message."""
    with pytest.raises(SamplesError, match="is not on disk") as raised:
        read_samples(tmp_path, recording())
    assert mentioning(raised.value.problems, "normal state of a fresh clone")


# --- the declared shape is a parameter, and the header is read, not parsed ------------------


def test_the_declared_shape_is_a_parameter_and_not_a_constant(tmp_path: Path) -> None:
    """Another dataset declares another variant. The three values are `DS-003`'s, not the module's
    — the same shape of declaration as `DS003_DIFFICULTY` in `events.py`.

    And it shows what the declaration buys. MNE reads a `VECTORIZED` header **without complaining**
    and lays the same bytes out in another order, so the values come out different and nothing looks
    wrong. The declaration is what turns that into a refusal.
    """
    triplet(tmp_path, orientation="VECTORIZED")
    with pytest.raises(SamplesError, match="DataOrientation is 'VECTORIZED'"):
        read_samples(tmp_path, recording())

    declared_vectorized = BinaryShape(
        data_format="BINARY",
        data_orientation="VECTORIZED",
        binary_format="IEEE_FLOAT_32",
        bytes_per_sample=4,
        source="this test",
    )
    samples = read_samples(tmp_path, recording(), declared_vectorized)
    assert samples.n_channels == len(NAMES)
    assert samples.n_samples == SAMPLES
    assert not np.allclose(samples.data, expected_volts()), (
        "the same bytes read under the other orientation gave the same values, so this fixture "
        "cannot show what the declaration is for"
    )


def test_the_declaration_says_where_it_came_from() -> None:
    assert "all 18 released participants" in DS003_BRAINVISION.source
    assert "pybv 0.7.6" in DS003_BRAINVISION.source
    assert DS003_BRAINVISION.bytes_per_sample == 4


def test_the_header_reader_skips_comments_sections_and_the_channel_table() -> None:
    declared = header_declarations(
        "\n".join(
            [
                "Brain Vision Data Exchange Header File Version 1.0",
                "; DataFormat=LIES",
                "[Common Infos]",
                "DataFormat=BINARY",
                "NumberOfChannels=24",
                "[Channel Infos]",
                "Ch1=Pz,,0.1,µV",
            ]
        )
    )
    assert declared == {"DataFormat": "BINARY", "NumberOfChannels": "24"}
    assert "Ch1" not in declared, "a channel row is not a declaration about the file"
