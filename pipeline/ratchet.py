"""L1 ratchet policy — pure data, no file I/O, no IDB access.

Extracted from ``pipeline/cli.py`` cmd_match's ratchet section
(2026-11-26-pipeline-architecture-audit.md §3.3 PR2).  The CLI keeps the
side effects (reading/writing baselines, restoring the baseline+detail pair,
printing, exiting); this module only answers one question:

    prev + cur + policy  ->  decision

Decision actions (strings, see ``ACTION_*``):

* ``accept`` — current L1 is >= previous; nothing to do.
* ``rebaseline`` — explicit ``--rebaseline <reason>``; write current
  baseline with the rebaseline record.
* ``semantic_exempt`` — L1 dropped but L1 + L1_semantic did not; maintain
  baseline without a write (register-allocation migration, not a real loss).
* ``align_pairing_infra`` — L1 dropped together with coverage only and the
  population is stable; write the pairing-infra record and align baseline.
* ``regression`` — real byte-domain regression; restore the previous
  baseline+detail pair and exit non-zero.

All threshold/field semantics mirror the pre-extraction ``cli.py`` code
exactly, including the C1a audit rule that population changes block the
pairing-infra auto-alignment.
"""

ACTION_ACCEPT = 'accept'
ACTION_REBASELINE = 'rebaseline'
ACTION_SEMANTIC_EXEMPT = 'semantic_exempt'
ACTION_ALIGN_PAIRING_INFRA = 'align_pairing_infra'
ACTION_REGRESSION = 'regression'


def _stats_view(doc):
    """Project the ratchet-relevant fields of a baseline document."""
    if not isinstance(doc, dict):
        return {
            'l1': 0,
            'semantic': 0,
            'matched': None,
            'symbols': None,
            'carrier_paired': None,
        }
    stats = doc.get('stats') or {}
    if not isinstance(stats, dict):
        stats = {}
    carrier = stats.get('carrier') or {}
    return {
        'l1': stats.get('match_L1', 0),
        'semantic': stats.get('match_L1_semantic', 0),
        'matched': stats.get('matched'),
        'symbols': stats.get('symbols'),
        'carrier_paired': carrier.get('paired') if isinstance(carrier, dict) else None,
    }


def _population(view):
    return {'matched': view['matched'], 'symbols': view['symbols']}


def decide(prev, cur, policy=None):
    """Evaluate the L1 ratchet policy for one match run.

    Parameters
    ----------
    prev : dict | None
        Previous baseline document (``None`` when no baseline existed).
        Only ``stats.match_L1``, ``stats.match_L1_semantic``,
        ``stats.matched``, ``stats.symbols`` and ``stats.carrier.paired``
        are consulted.
    cur : dict
        Current baseline document (same shape as ``prev``).
    policy : dict | None
        ``rebase_reason`` (str or None) and ``at`` (timestamp string used
        inside the recorded rebaseline metadata; callers pass the clock).

    Returns
    -------
    dict
        Pure-data decision with ``action``, ``accepted``, ``exit_code``,
        ``write_baseline``, ``restore_pair``, ``rebaseline_record``,
        ``population_changed``, ``coverage_dropped``,
        ``pairing_infra_blocked_by_population``, ``semantic_exempted``,
        and the projected ``prev``/``cur`` values.
    """
    policy = policy or {}
    p = _stats_view(prev)
    c = _stats_view(cur)
    prev_pop = (p['matched'], p['symbols'])
    cur_pop = (c['matched'], c['symbols'])

    # 总体（matched/symbols）变了 -> 两次 L1 不可直接比较（旧 cli.py 告警语义）。
    pop_changed = (prev_pop[1] is not None and cur_pop[1] is not None
                   and prev_pop != cur_pop)
    # coverage 侧（matched 或 carrier.paired）下降。
    cov_drop = (
        (prev_pop[0] is not None and cur_pop[0] is not None
         and cur_pop[0] < prev_pop[0])
        or (p['carrier_paired'] is not None and c['carrier_paired'] is not None
            and c['carrier_paired'] < p['carrier_paired'])
    )

    rebase_reason = policy.get('rebase_reason')
    at = policy.get('at', '')

    decision = {
        'action': ACTION_ACCEPT,
        'accepted': True,
        'exit_code': 0,
        'write_baseline': False,
        'restore_pair': False,
        'rebaseline_record': None,
        'population_changed': pop_changed,
        'coverage_dropped': cov_drop,
        'pairing_infra_blocked_by_population': False,
        'semantic_exempted': False,
        'prev': {
            'l1': p['l1'],
            'semantic': p['semantic'],
            'population': _population(p),
            'carrier_paired': p['carrier_paired'],
        },
        'cur': {
            'l1': c['l1'],
            'semantic': c['semantic'],
            'population': _population(c),
            'carrier_paired': c['carrier_paired'],
        },
    }

    if rebase_reason:
        decision.update({
            'action': ACTION_REBASELINE,
            'write_baseline': True,
            'rebaseline_record': {
                'reason': rebase_reason,
                'at': at,
                'prev_match_L1': p['l1'],
                'cur_match_L1': c['l1'],
                'prev_population': _population(p),
                'cur_population': _population(c),
            },
        })
    elif c['l1'] < p['l1']:
        # [R94d] 语义等价豁免：L1 下降但 L1+semantic 不下降 ⇒ 非真退步
        # （寄存器分配差导致 byte-perfect → semantic-only 的迁移不算退步）。
        if p['l1'] + p['semantic'] <= c['l1'] + c['semantic']:
            decision.update({
                'action': ACTION_SEMANTIC_EXEMPT,
                'semantic_exempted': True,
            })
        elif cov_drop and not pop_changed:
            # [双账分账 2026-11-22 架构审计 B4 + C1a 复核修正]
            # L1 降而 coverage 同降 = 配对/测量域事件 —— 仅当总体稳定
            # (pop_changed=False) 才允许自动对齐；总体变化下的同降可能是真
            # 损失（单元蒸发/唯一定义源压制），一律要求显式 rebaseline。
            record = {
                'category': 'pairing-infra',
                'prev_match_L1': p['l1'],
                'cur_match_L1': c['l1'],
                'prev_population': _population(p),
                'cur_population': _population(c),
                'prev_carrier_paired': p['carrier_paired'],
                'cur_carrier_paired': c['carrier_paired'],
                'reason': ('L1 %d→%d 且 coverage 同降(matched %s→%s, '
                           'carrier.paired %s→%s)=配对/测量域事件且总体'
                           '稳定——双账自动对齐; 字节域棘轮不受影响'
                           % (p['l1'], c['l1'], prev_pop[0], cur_pop[0],
                              p['carrier_paired'], c['carrier_paired'])),
                'at': at,
            }
            decision.update({
                'action': ACTION_ALIGN_PAIRING_INFRA,
                'write_baseline': True,
                'rebaseline_record': record,
            })
        else:
            decision.update({
                'action': ACTION_REGRESSION,
                'accepted': False,
                'exit_code': 1,
                'restore_pair': True,
                'pairing_infra_blocked_by_population': bool(cov_drop and pop_changed),
            })

    return decision


def identity_diff(prev_ids, cur_ids):
    """Function-identity set difference used by the regression diagnostics."""
    prev_set = set(map(tuple, prev_ids or []))
    cur_set = set(map(tuple, cur_ids or []))
    return {
        'lost': sorted(prev_set - cur_set),
        'gain': sorted(cur_set - prev_set),
    }
