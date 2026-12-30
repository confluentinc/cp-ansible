# Refer to this doc to get an overview of all tags used inside the cp-ansible project

Refer https://docs.ansible.com/ansible/latest/user_guide/playbooks_tags.html to know more about ansible tags
While running cp-ansible, you can use --tags or --skip-tags to run or skip any specific tag. E.g.
ansible-playbook -i hosts.yml confluent.platform.all --tags 'tag-name'
ansible-playbook -i hosts.yml confluent.platform.all --skip-tags 'tag-name'

***

### Tag - always

Description: To make a task/play run always regardless of the tag specified. It's a default ansible tag.

***

### Tag - certificate_authority

Description: To generate the certificate authority (CA) if TLS encryption is enabled and using self-signed certificates.

***

### Tag - common

Description: Runs the common role. For performing all tasks common to the components.

***

### Tag - configuration

Description: For all configuration related tasks. Creating, editing, changing permissions for component config files.

***

### Tag - control_center

Description: For all control center tasks - installing, configuring. Runs the control_center role.

***

### Tag - filesystem

Description: For all filesystem related tasks across components - creating directory, setting permissions.

***

### Tag - health_check

Description: For health check of all components. Runs health_check.yml inside all component roles.

***

### Tag - kafka_broker

Description: For all kafka broker tasks - installing, configuring. Runs the kafka_broker role.

***

### Tag - kafka_connect

Description: For all kafka connect tasks - installing, configuring. Runs the kafka_connect role.

***

### Tag - kafka_connect_replicator

Description: For all kafka connect replicator tasks - installing, configuring. Runs the kafka_connect_replicator role.

***

### Tag - kafka_rest

Description: For all kafka rest tasks - installing, configuring. Runs the kafka_rest role.

***

### Tag - ksql

Description: For all ksql tasks - installing, configuring. Runs the ksql role.

***

### Tag - log

Description: For all log and log4j related tasks.

***

### Tag - masterkey

Description: To generate secrets protection masterkey if secrets protection enabled.

***

### Tag - pip-package

Decription: To install pip and pip packages. Skip this if already have installed pip packages.

***

### Tag - package

Description: This is applied to all package installation related tasks (common and CP packages). Skip this if you don't want to reinstall.

***

### Tag - cp_package

Description: Applied to all confluent packages installation tasks. This could be used when someone just wants to upgrade CP packages.

***

### Tag - privileged

Description: This tag is applied to tasks which require root access. Skip this tag if running without root permission.

***

### Tag - schema_registry

Description: For all schema registry tasks - installing, configuring. Runs the schema_registry role.

***

### Tag - ssl

Description: To run role ssl for all components. Run when anything related to keys/certs are changed.

***

### Tag - sysctl

Description: For sysctl related tasks on the kafka broker.

***

### Tag - systemd

Description: For all component service and systemd related tasks.

***

### Tag - validate

Description: To validate all of the aforementioned things.

***

### Tag - validate_ansi_version

Description: To verify if supported ansible versions are being used.

***

### Tag - validate_python_version

Description: To verify if supported python versions are being used.

***

### Tag - validate_disk_usage

Description: Pre flight check. To check free space for package installation.

***

### Tag - validate_hash_merge

Description: To check if hash merge is enabled in ansible.cfg.

***

### Tag - validate_internet_access

Description: Pre flight check. To check internet access for confluent packages/archive.

***

### Tag - validate_memory_usage

Description: Pre flight check. To validate if enough free memory is available to install components on the host machines.

***

### Tag - validate_memory_usage_control_center

Description: Pre flight check. As name suggests.

***

### Tag - validate_memory_usage_kafka_broker

Description: Pre flight check. As name suggests.

***

### Tag - validate_memory_usage_kafka_connect

Description: Pre flight check. As name suggests.

***

### Tag - validate_memory_usage_kafka_connect_replicator

Description: Pre flight check. As name suggests.

***

### Tag - validate_memory_usage_kafka_rest_proxy

Description: Pre flight check. As name suggests.

***

### Tag - validate_memory_usage_ksql

Description: Pre flight check. As name suggests.

***

### Tag - validate_memory_usage_schema_registry

Description: Pre flight check. As name suggests.

***

### Tag - validate_memory_usage_zookeeper

Description: Pre flight check. As name suggests.

***

### Tag - validate_os_version

Description: Pre flight check. To confirm supported versions of rhel, ubuntu or debian.

***

### Tag - validate_ssl_keys_certs

Description: Pre flight check. Validate keys and certs if custom_certs provided.

***

### Tag - validate_tmp_access

Description: Pre flight check. Check if /tmp directory exists or not.

***

### Tag - zookeeper

Description: For all zookeeper tasks - installing, configuring. Runs the zookeeper role.

***

### Tag - migrate_to_dual_write

Description: To pause Zookeeper to Kraft migration at Dual Write mode (HYBRID_DUAL_WRITE: KRaft controllers active, some brokers still on ZooKeeper). Used to manually validate the metadata/ACLs before moving to Kraft mode. Alias: `migrate_to_hybrid_dual_write`.

***

### Tag - migrate_to_hybrid_dual_write

Description: Alias for `migrate_to_dual_write`. Recommended name when using the full 3-phase migration flow (`migrate_to_hybrid_dual_write` -> `migrate_to_pure_dual_write` -> `finalize_migration`).

***

### Tag - migrate_to_pure_dual_write

Description: From Dual Write mode, migrates all brokers to KRaft (`process.roles=broker`) without touching the controllers. Cluster reaches PURE_DUAL_WRITE: KRaft is the source of truth and no ZooKeeper-mode brokers remain, but the migration is still rollback-able (`KRaftToZKRollback.yml --tags rollback_to_hybrid`). This is the phase to soak test/validate the cluster as if it were fully KRaft, before finalizing. After the broker restarts, the controllers confirm over Jolokia that every broker runs in KRaft mode (the same check as `finalize_migration`) before reporting PURE_DUAL_WRITE.

***

### Tag - finalize_migration

Description: From PURE_DUAL_WRITE, takes the controllers out of migration mode and completes the migration. This step is irreversible - only run it once you're done soak testing in PURE_DUAL_WRITE. Before changing any controller, each controller checks over Jolokia that no broker is still running in ZooKeeper mode (`MigratingZkBrokerCount` is 0) and that every broker in the `kafka_broker` inventory group is active (`ActiveBrokerCount`); the run fails otherwise. The check runs on the same controller hosts that are about to be finalized, so it applies even with `--limit`. If you use a custom Jolokia access control file (`jolokia_access_control_custom_file_enabled`), it must allow reading `ZkMigrationState`, `MigratingZkBrokerCount` and `ActiveBrokerCount` on `kafka.controller:type=KafkaController`.

***

### Tag - migrate_to_kraft

Description: Legacy alias that runs `migrate_to_pure_dual_write` followed immediately by `finalize_migration` in one pass (no opportunity to soak test in between). Used only when the cluster is currently in Dual Write mode. Prefer `migrate_to_pure_dual_write` + `finalize_migration` as two separate runs if you need to validate the cluster before finalizing.

***

### Tag - rollback_to_hybrid

Description: Rolls a cluster in PURE_DUAL_WRITE back to HYBRID_DUAL_WRITE (reverts brokers off KRaft; controllers remain active). Run via `KRaftToZKRollback.yml --tags rollback_to_hybrid`.

***

### Tag - rollback_to_premigration

Description: Rolls a cluster in HYBRID_DUAL_WRITE (or PURE_DUAL_WRITE) all the way back to pure ZooKeeper (pre-migration). Run via `KRaftToZKRollback.yml --tags rollback_to_premigration`.

***

###Tag - validate_jolokia

Description: To validate Jolokia access control configurations.

****
