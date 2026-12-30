import logging
from types import SimpleNamespace

from propka.coupled_groups import NonCovalentlyCoupledGroups


def test_swap_report_streams_sections_in_swap_order(monkeypatch, caplog):
    reporter = NonCovalentlyCoupledGroups()
    groups = [SimpleNamespace(label=name, get_determinant_string=lambda: '')
              for name in 'ABC']
    conformation = SimpleNamespace(calculate_folding_energy=None)
    swaps = []

    def record_swap(left, right):
        swaps.append(left[0].label + right[0].label)

    monkeypatch.setattr(reporter, 'is_coupled_protonation_state_probability',
                        lambda *args, **kwargs: {})
    monkeypatch.setattr(reporter, 'make_data_to_string', lambda *args: '')
    monkeypatch.setattr(reporter, 'swap_interactions', record_swap)
    with caplog.at_level(logging.INFO, logger='propka.coupled_groups'):
        reporter.print_system(conformation, groups)

    assert swaps == ['AB', 'AC', 'BC', 'AB', 'AC', 'AB', 'BC',
                     'AB', 'AC', 'BC', 'AC', 'BC']
    sections = [m for m in caplog.messages if m.startswith('Swapping')]
    assert len(sections) == 7
    assert all(m.count('Swapping') == 1 for m in sections)
