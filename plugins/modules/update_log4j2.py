#!/usr/bin/python

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = '''
---
module: update_log4j2
short_description: Update log4j2 YAML RollingFile policies and configure log redaction
version_added: "1.0.0"
description:
    - Removes TimeBasedTriggeringPolicy from RollingFile appenders in a log4j2 YAML file and adds/updates SizeBasedTriggeringPolicy and DefaultRolloverStrategy.
    - Adds index-based rotation pattern (%i) to filePattern if not present, preserving any existing date patterns (%d{...}) for human readability.
    - Configures DefaultRolloverStrategy with Delete action using a filename regex derived from filePattern to ensure proper cleanup of both old-pattern and new-pattern
      log files when file count exceeds the specified maximum.
    - Optionally updates the root logger level and adds a Rewrite appender with RedactorPolicy for log redaction.
requirements:
    - PyYAML
options:
    path:
        type: str
        required: true
        description:
            - Path to the log4j2 YAML file to update.
    size:
        type: str
        required: true
        description:
            - Value for SizeBasedTriggeringPolicy (e.g., '100MB').
    max:
        type: str
        required: true
        description:
            - Value for DefaultRolloverStrategy max (e.g., '10').
    root_level:
        type: str
        required: false
        description:
            - If set, update the root logger level to this value.
    root_appenders:
        type: list
        elements: str
        required: true
        description:
            - List of appender names to set in the root logger's AppenderRef.
    add_redactor:
        type: bool
        required: false
        default: false
        description:
            - Whether to add/update a Rewrite appender with RedactorPolicy.
            - When enabled, uses 1-to-1 mapping between redactor_logger_names and redactor_refs.
            - Each logger in redactor_logger_names[i] will have redactor_refs[i] removed from its AppenderRef and replaced with RedactorAppender.
    redactor_refs:
        type: list
        elements: str
        required: false
        description:
            - List of appender names the RedactorAppender should reference.
            - Must have the same length as redactor_logger_names for 1-to-1 mapping.
            - redactor_logger_names[i] will have redactor_refs[i] removed from its AppenderRef.
    redactor_rules:
        type: str
        required: false
        description:
            - Path to the redactor rules file.
    redactor_policy_refresh_interval:
        type: str
        required: false
        description:
            - Policy refresh interval for the RedactorAppender (e.g., '60').
    redactor_logger_names:
        type: list
        elements: str
        required: false
        description:
            - List of logger names to apply the RedactorAppender to.
    charset:
        type: str
        required: false
        description:
            - Charset to set for PatternLayout in all appenders (e.g., 'UTF-8', 'IBM-1047' for EBCDIC on z/OS).
            - If not specified, charset will not be modified.
author:
    - Mansi Sinha (@mansisinha)
'''

EXAMPLES = '''
# Update log4j2.yaml policies and configure robust log cleanup
- name: Update log4j2.yaml policies
  update_log4j2:
    path: /path/to/log4j2.yaml
    size: 100MB
    max: 10
    root_level: INFO
    root_appenders:
      - RollingFile
# Result:
# - Removes TimeBasedTriggeringPolicy, adds SizeBasedTriggeringPolicy
# - Adds %i to filePattern (e.g., server.log.%d{yyyy-MM-dd-HH}.%i)
# - Configures DefaultRolloverStrategy with Delete action using a regex derived from filePattern
#   (^server\.log\.\d+-\d+-\d+-\d+(\.\d+)?$)
# - Delete action ensures cleanup of BOTH old files (server.log.2024-10-06-14)
#   and new files (server.log.2024-10-06-15.1) when total count exceeds 10

# Update log4j2.yaml with log redaction using Rewrite appender
- name: Update log4j2.yaml with redactor appender
  update_log4j2:
    path: /path/to/log4j2.yaml
    size: 100MB
    max: 10
    root_level: INFO
    root_appenders:
      - ConnectAppender
      - STDOUT
    add_redactor: true
    redactor_refs:
      - ConnectAppender
      - FileAppender
    redactor_rules: /etc/kafka/redactor-rules.json
    redactor_logger_names:
      - Root
      - org.apache.kafka
# Result: 1-to-1 mapping
# Root logger: ConnectAppender removed, gets [STDOUT, RedactorAppender]
# org.apache.kafka logger: FileAppender removed, gets [RedactorAppender] + any existing non-FileAppender refs
# RedactorAppender handles both ConnectAppender and FileAppender with redaction
'''

RETURN = '''
changed:
    description: Whether the file was changed
    type: bool
    returned: always
message:
    description: Summary of actions taken
    type: str
    returned: always
'''

import os
import re
from ansible.module_utils.basic import AnsibleModule
try:
    import yaml
except ImportError:
    HAS_YAML = False
else:
    HAS_YAML = True


def update_logger_appender_refs(logger, logger_redacted_appender, redactor_name):
    """
    Update a logger's AppenderRef list by removing the redacted appender and adding the redactor appender.

    Args:
        logger: The logger dictionary to update
        logger_redacted_appender: The appender to remove from this logger
        redactor_name: The redactor appender name to add

    Returns:
        bool: True if the logger was changed, False otherwise
    """
    # Ensure AppenderRef is a list
    if 'AppenderRef' not in logger:
        logger['AppenderRef'] = []
    elif isinstance(logger['AppenderRef'], dict):
        logger['AppenderRef'] = [logger['AppenderRef']]

    # Remove this logger's specific redacted appender and add redactor appender
    current_refs = [ref.get('ref') for ref in logger['AppenderRef']]
    # Keep only appenders that are NOT this logger's redacted appender
    filtered_refs = [ref for ref in current_refs if ref != logger_redacted_appender]
    # Add redactor if not already present
    if redactor_name not in filtered_refs:
        filtered_refs.append(redactor_name)

    # Update AppenderRef if changed
    new_refs = [{'ref': ref} for ref in filtered_refs]
    if logger['AppenderRef'] != new_refs:
        logger['AppenderRef'] = new_refs
        return True
    return False


_REGEX_SPECIAL = set('.^$*+?()[]{}|\\')
_NUMERIC_DATE_FORMAT = re.compile(r'^[yMdHhmsS]+(?:[^A-Za-z]+[yMdHhmsS]+)*$')
_PATTERN_TOKEN = re.compile(r'%d(?:\{([^}]*)\})?(?:\{[^}]*\})?|%i')


def _regex_literal(text):
    """Escape for java.util.regex (and Python re): backslash only regex metacharacters."""
    return ''.join('\\' + c if c in _REGEX_SPECIAL else c for c in text)


def _date_regex(fmt):
    fmt = fmt or 'yyyy-MM-dd'
    # MMM/MMMM are month names, not digits
    if not _NUMERIC_DATE_FORMAT.match(fmt) or 'MMM' in fmt:
        return None
    # each run of date letters -> digits, separators kept literally
    return re.sub(r'[yMdHhmsS]+', lambda m: '\\d+', _regex_literal(fmt))


def build_delete_condition(file_pattern, base_file):
    """Build the Delete IfFileName condition from the rolled-file naming in filePattern.

    Returns {'regex': ...} matching exactly this appender's rolled files, e.g.
      connect-%d{yyyy-MM-dd-HH}.log.%i -> ^connect-\\d+-\\d+-\\d+-\\d+\\.log(\\.\\d+)?$
      control-center-%i.log            -> ^control-center-\\d+\\.log$
    A glob such as control-center-*.log would also match sibling appenders in the same
    directory (control-center-streams.log), and Delete would remove their files.
    When the pattern has a date, a trailing .%i is optional so files rolled before
    cp-ansible appended %i (server.log.2024-10-06-14) are still cleaned up.
    Falls back to the glob '<fileName>.*' when filePattern is missing, holds ${...}
    lookups, or uses a non-numeric date format.
    """
    fallback = {'glob': base_file + '.*'}
    rolled = file_pattern[file_pattern.rfind('/') + 1:] if file_pattern else ''
    if not rolled or '${' in rolled:
        return fallback

    parts = []
    pos = 0
    has_date = False
    for m in _PATTERN_TOKEN.finditer(rolled):
        parts.append(_regex_literal(rolled[pos:m.start()]))
        if m.group(0) == '%i':
            parts.append('\\d+')
        else:
            date_rx = _date_regex(m.group(1))
            if date_rx is None:
                return fallback
            parts.append(date_rx)
            has_date = True
        pos = m.end()
    tail = rolled[pos:]
    if '%' in tail:
        return fallback
    parts.append(_regex_literal(tail))
    body = ''.join(parts)

    strict = '^' + body + '$'
    if has_date and body.endswith('\\.\\d+'):
        relaxed = '^' + body[:-len('\\.\\d+')] + '(\\.\\d+)?$'
        if not re.match(relaxed, base_file):
            return {'regex': relaxed}
    if re.match(strict, base_file):
        return fallback
    return {'regex': strict}


def main():

    module_args = dict(
        path=dict(type='str', required=True),
        size=dict(type='str', required=True),
        max=dict(type='str', required=True),
        root_level=dict(type='str', required=False, default=None),
        root_appenders=dict(type='list', elements='str', required=True),
        add_redactor=dict(type='bool', required=False, default=False),
        redactor_refs=dict(type='list', elements='str', required=False),
        redactor_rules=dict(type='str', required=False),
        redactor_policy_refresh_interval=dict(type='str', required=False),
        redactor_logger_names=dict(type='list', elements='str', required=False),
        charset=dict(type='str', required=False, default=None),
    )

    result = dict(changed=False, message='')
    module = AnsibleModule(argument_spec=module_args, supports_check_mode=True)
    if not HAS_YAML:
        module.fail_json(
            msg="The python PyYAML module is required on Target nodes. "
                "Install it with 'pip install PyYAML'"
        )

    path = module.params['path']
    size = module.params['size']
    max_backup = module.params['max']
    root_level = module.params['root_level']
    root_appenders = module.params['root_appenders']

    # New redactor parameters
    add_redactor = module.params['add_redactor']
    redactor_refs = module.params['redactor_refs']
    redactor_rules = module.params['redactor_rules']
    redactor_policy_refresh_interval = module.params['redactor_policy_refresh_interval']
    redactor_logger_names = module.params['redactor_logger_names'] or []
    
    # Charset parameter
    charset = module.params['charset']

    # Validate parameters when adding redactor
    if add_redactor:
        if not redactor_refs:
            module.fail_json(msg="redactor_refs is required when add_redactor=true", **result)
        if not redactor_rules:
            module.fail_json(msg="redactor_rules is required when add_redactor=true", **result)
        if not redactor_logger_names:
            module.fail_json(msg="redactor_logger_names is required when add_redactor=true", **result)
        if len(redactor_refs) != len(redactor_logger_names):
            module.fail_json(
                msg=f"number of appenderRefs ({len(redactor_refs)}) and "
                    f"logger_name ({len(redactor_logger_names)}) must be equal",
                **result
            )

    if not os.path.exists(path):
        module.fail_json(msg=f"File {path} does not exist.", **result)

    with open(path, 'r') as f:
        data = yaml.safe_load(f)

    changed = False
    # Normalize RollingFile to always be a list for processing
    rollingfiles = data['Configuration']['Appenders'].get('RollingFile', [])
    single_rollingfile = False
    if isinstance(rollingfiles, dict):
        rollingfiles = [rollingfiles]
        single_rollingfile = True
    # Update RollingFile appenders
    for appender in rollingfiles:
        # Remove direct TimeBasedTriggeringPolicy if present
        if 'TimeBasedTriggeringPolicy' in appender:
            appender.pop('TimeBasedTriggeringPolicy')
            changed = True
        # If Policies block exists, remove TimeBasedTriggeringPolicy from it and add/update SizeBasedTriggeringPolicy
        if 'Policies' in appender and isinstance(appender['Policies'], dict):
            if 'TimeBasedTriggeringPolicy' in appender['Policies']:
                appender['Policies'].pop('TimeBasedTriggeringPolicy')
                changed = True
            if appender['Policies'].get('SizeBasedTriggeringPolicy', {}).get('size') != size:
                appender['Policies']['SizeBasedTriggeringPolicy'] = {'size': size}
                changed = True
        else:
            # If no Policies block, add SizeBasedTriggeringPolicy as a direct key
            if appender.get('SizeBasedTriggeringPolicy', {}).get('size') != size:
                appender['SizeBasedTriggeringPolicy'] = {'size': size}
                changed = True
        if 'filePattern' in appender:
            original_pattern = appender['filePattern']

            if '%i' not in original_pattern:
                new_pattern = original_pattern + '.%i'
                appender['filePattern'] = new_pattern
                changed = True

        # Update charset in PatternLayout if specified
        if charset and 'PatternLayout' in appender:
            if isinstance(appender['PatternLayout'], dict):
                if appender['PatternLayout'].get('charset') != charset:
                    appender['PatternLayout']['charset'] = charset
                    changed = True

        max_backup_value = int(max_backup) if max_backup.isdigit() else max_backup

        file_name = appender.get('fileName', '')
        if file_name:
            if '/' in file_name:
                base_path = file_name[:file_name.rfind('/')]
                base_file = file_name[file_name.rfind('/') + 1:]
            else:
                base_path = '.'
                base_file = file_name

            file_name_condition = build_delete_condition(appender.get('filePattern', ''), base_file)

            # 'max' caps the %i index in filePattern; log4j2 defaults it to 7 if unset
            rollover_strategy = {
                'max': max_backup_value,
                'Delete': {
                    'basePath': base_path,
                    'maxDepth': 1,
                    'IfFileName': file_name_condition,
                    'IfAccumulatedFileCount': {
                        'exceeds': max_backup_value
                    }
                }
            }

            if appender.get('DefaultRolloverStrategy') != rollover_strategy:
                appender['DefaultRolloverStrategy'] = rollover_strategy
                changed = True
        else:
            if appender.get('DefaultRolloverStrategy', {}).get('max') != max_backup_value:
                appender['DefaultRolloverStrategy'] = {'max': max_backup_value}
                changed = True
    # Write back as dict if only one RollingFile appender, else as list
    if rollingfiles:
        data['Configuration']['Appenders']['RollingFile'] = (
            rollingfiles[0] if single_rollingfile and len(rollingfiles) == 1
            else rollingfiles
        )

    # Update charset in Console appender PatternLayout if specified
    if charset:
        appenders = data['Configuration']['Appenders']
        if 'Console' in appenders:
            console_appenders = appenders['Console']
            # Handle both single Console appender (dict) and multiple (list)
            if isinstance(console_appenders, dict):
                console_appenders = [console_appenders]
            elif not isinstance(console_appenders, list):
                console_appenders = []
            
            for console_appender in console_appenders:
                if 'PatternLayout' in console_appender:
                    if isinstance(console_appender['PatternLayout'], dict):
                        if console_appender['PatternLayout'].get('charset') != charset:
                            console_appender['PatternLayout']['charset'] = charset
                            changed = True
            
            # Write back Console appender(s)
            if len(console_appenders) == 1:
                appenders['Console'] = console_appenders[0]
            elif len(console_appenders) > 1:
                appenders['Console'] = console_appenders

    # Optionally update root logger level and update root logger appenders
    loggers = data['Configuration'].get('Loggers', {})
    redactor_name = 'RedactorAppender'

    if 'Root' in loggers:
        root_logger = loggers['Root']

        # Update level if needed
        if root_level and root_logger.get('level') != root_level:
            root_logger['level'] = root_level
            changed = True

        # Only update root logger appenders if redactor is NOT enabled
        # If redactor is enabled, root logger will be handled in the redactor logger loop
        if not add_redactor:
            # Update AppenderRef
            new_refs = [{'ref': ref} for ref in root_appenders]
            if root_logger.get('AppenderRef', []) != new_refs:
                root_logger['AppenderRef'] = new_refs
                changed = True

    # Add or update Rewrite appender with RedactorPolicy if requested
    if add_redactor:
        appenders = data['Configuration']['Appenders']

        # Create the RedactorPolicy configuration
        redactor_policy = {
            'name': 'io.confluent.log4j2.redactor.RedactorPolicy',
            'rules': redactor_rules
        }

        if redactor_policy_refresh_interval:
            redactor_policy['refreshInterval'] = redactor_policy_refresh_interval

        # Create the Rewrite appender config with RedactorPolicy
        rewrite_config = {
            'name': redactor_name,
            'RedactorPolicy': redactor_policy,
            'AppenderRef': [{'ref': ref} for ref in list(set(redactor_refs))]
        }

        # Check if Rewrite appender already exists with exactly the same configuration
        existing_rewrite = appenders.get('Rewrite')
        if existing_rewrite != rewrite_config:
            # If it doesn't exist or is different, update it
            appenders['Rewrite'] = rewrite_config
            changed = True

        # Update specified loggers to include the redactor appender
        if redactor_logger_names:
            # Make sure Loggers section exists and Logger is a list
            if 'Loggers' not in data['Configuration']:
                data['Configuration']['Loggers'] = {}

            if 'Logger' not in data['Configuration']['Loggers']:
                data['Configuration']['Loggers']['Logger'] = []
            elif isinstance(data['Configuration']['Loggers']['Logger'], dict):
                data['Configuration']['Loggers']['Logger'] = [data['Configuration']['Loggers']['Logger']]

            # For each specified logger, ensure it has the redactor appender
            loggers_list = data['Configuration']['Loggers']['Logger']
            for i, logger_name in enumerate(redactor_logger_names):
                # Get the corresponding appender for this logger
                logger_redacted_appender = redactor_refs[i]

                # Handle Root logger specially
                if logger_name == 'Root':
                    root_logger = data['Configuration']['Loggers']['Root']
                    # Update the root logger's appender references
                    if update_logger_appender_refs(root_logger, logger_redacted_appender, redactor_name):
                        changed = True
                    continue

                # Find the logger by name (case sensitive match)
                found = False
                for logger in loggers_list:
                    if logger.get('name') == logger_name:
                        found = True
                        # Update the logger's appender references
                        if update_logger_appender_refs(logger, logger_redacted_appender, redactor_name):
                            changed = True
                        break

                # If logger not found, add it (with exact name, preserving case)
                if not found:
                    new_logger = {
                        'name': logger_name,
                        'level': 'info',  # Default level
                        'additivity': False,
                        'AppenderRef': [{'ref': redactor_name}]
                    }
                    loggers_list.append(new_logger)
                    changed = True

            # If only one logger and it was originally a dict, convert back to dict
            if len(loggers_list) == 1 and isinstance(data['Configuration']['Loggers'].get('Logger', []), dict):
                data['Configuration']['Loggers']['Logger'] = loggers_list[0]

    if changed and not module.check_mode:
        with open(path, 'w') as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False)

        result['message'] = (
            f"Updated {path}: removed TimeBasedTriggeringPolicy, "
            f"added/updated SizeBasedTriggeringPolicy, added index counter (%i) "
            f"to filePattern while preserving date information, and configured "
            f"DefaultRolloverStrategy with Delete action to ensure proper cleanup "
            f"of old and new log files when count exceeds {max_backup}."
        )
        if root_level:
            result['message'] += f" Set root logger level to {root_level}."

        # Update message for root logger appenders
        if not add_redactor:
            result['message'] += f" Set root logger appenders to {root_appenders}."

        if add_redactor:
            result['message'] += (
                f" Added/updated Rewrite appender '{redactor_name}', "
                f"referencing {redactor_refs} to {len(redactor_logger_names)} "
                f"logger(s)."
            )
        if charset:
            result['message'] += f" Set charset to {charset} for PatternLayout in appenders."
    else:
        result['message'] = "No changes needed."

    result['changed'] = changed
    module.exit_json(**result)


if __name__ == '__main__':
    main()
