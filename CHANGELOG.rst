================================
Ansible Playbooks for Confluent Platform - Release Notes
================================

.. contents:: Topics

8.0.9
======
Breaking Changes
-------------
- Playbooks now fail early if the directory set in ``tmp_dir`` (default ``/tmp``) does not exist or is mounted ``noexec``. If your hosts mount ``/tmp`` as ``noexec``, set ``tmp_dir`` in your inventory before upgrading, to an existing directory that is not mounted ``noexec`` and that the Ansible user and the service users can access.

New features
-------------
- N/A

Notable enhancements
-------------
- New ``tmp_dir`` variable (default ``/tmp``) sets the directory for temporary files on managed hosts. It is used for deployment staging files and the default ``ksql_rocksdb_path``, and is passed as ``java.io.tmpdir`` to the Confluent Platform services when it is not ``/tmp``.
- New ``kerberos_copy_keytab`` variable (default ``true``). Set it to ``false`` to skip copying keytab files when keytabs are managed externally and already present on the hosts.
- Added sample inventories for connecting to hosts through Google Cloud Identity-Aware Proxy (IAP).
- When a custom CP-Ansible filter fails, the error now shows the filter name, the error type and the failing code.

Notable Fixes
-------------
- Fixed ``pause_rolling_deployment``, ``kafka_controller_pause_rolling_deployment`` and ``kafka_broker_pause_rolling_deployment`` not pausing between nodes for KRaft controllers and brokers.
- Fixed the existing Prometheus JMX Exporter jar not being replaced when ``jmxexporter_version`` changes. The default jar file name now includes the version, so components with JMX Exporter enabled restart after the upgrade.
- Fixed ``<component>_max_log_files`` values above 7 not being honored with Log4j 2.
- Fixed rolled log files for Kafka Connect and Control Center never being deleted with Log4j 2.

8.0.8
======
Breaking Changes
-------------
- ``confluent_package_version`` is now required. CP-Ansible no longer ships a hardcoded default Confluent Platform version. Before upgrading, add ``confluent_package_version`` to your inventory, set to the CP version you want to install. See the CP-Ansible / Confluent Platform compatibility matrix: https://docs.confluent.io/ansible/current/ansible-requirements.html. If it is not set, the playbook will fail early.

New features
-------------
- Rootless (non-root) CP-Ansible install: end-to-end support for installing Confluent Platform as a non-root user.

Notable enhancements
-------------
- Control Center Next Gen (2.7.0+) packages are now fetched from version-numbered repository paths (for example ``.../rpm/2.7/`` instead of ``.../rpm/``); older versions and standard installations are unaffected, and air-gapped or mirrored setups can adjust the path via the new ``confluent_control_center_next_gen_versioned_from_minor_version`` variable.

Notable Fixes
-------------
- Fixed DN extraction from keystores truncating on colon-containing certificate fields.
- Fixed security.properties copy failing on a static/BYO masterkey with nothing to copy, by gating on the file actually existing on the controller.
- Scope archive-ownership chown to ``binary_base_path`` instead of the shared ``archive_destination_path``.
- Fixed Control Center Next Gen Basic Authentication by generating JAAS configuration with the correct Jetty login module.
- Fixed ``kafka_controller_quorum_voters`` to honor ``hostname_aliasing_enabled`` and use resolved controller hostnames instead of raw inventory hostnames, ensuring consistent and routable controller endpoints.


8.0.7
======
New features
-------------
- N/A

Notable enhancements
-------------
- This release adds protection against Common Vulnerabilites and Exposures found in Confluent Platform. More info: https://docs.confluent.io/platform/8.0/release-notes/index.html#cp-release-8-0-7

Notable Fixes
-------------
- N/A

8.0.6
======
New features
-------------
- Support bundle generation for CP-Ansible playbook runs.

Notable enhancements
-------------
- Added validation of CP package availability before installation: the playbook now fails early if the requested package version is unavailable, before removing the existing packages (https://github.com/confluentinc/cp-ansible/pull/2548).
- Introduced Confluent CLI v3.0.0 preflight assertion.

Notable fixes
-------------
- For the list of security and vulnerability issues fixed in this release, see https://support.confluent.io/hc/en-us/sections/360008413952-Security-Advisories-and-Security-Release-Notes
- Removed redundant double restart for kafka broker and kafka controller.
- Fixed the security.properties copy task so the file is correctly copied to the Ansible host.
- Fixed kafka-storage format failures on KRaft clusters with secrets protection enabled - the master key is now passed to the format step via the CONFLUENT_SECURITY_MASTER_KEY environment variable.
- Fixed custom certificate chain building for multi-tier and partial-chain PKIs - chains now assemble correctly for root + intermediate bundles and DoD-style partial chains.

8.0.5
======
Notable fixes
-------------
- For the list of security and vulnerability issues fixed in this release, see https://support.confluent.io/hc/en-us/sections/360008413952-Security-Advisories-and-Security-Release-Notes

Bug fixes
-------------
- Fixed kafka-storage format failures on KRaft clusters with secrets protection enabled — the masterkey is now passed via the CONFLUENT_SECURITY_MASTER_KEY env var (https://github.com/confluentinc/cp-ansible/pull/2477).

8.0.4
======

Notable fixes
-------------
- For the list of security and vulnerability issues fixed in this release, see https://support.confluent.io/hc/en-us/sections/360008413952-Security-Advisories-and-Security-Release-Notes

New features
-------------
- CP Ansible now supports using AWS Systems Manager (SSM) to establish connections to managed nodes.

Bug fixes
-------------
- Fixed an issue where pipefail caused failures when extracting distinguished names from keystores in mTLS setups.

v8.0.3
======

Notable fixes
-------------
- CP critical security and vulnerability fixes can be found at https://support.confluent.io/hc/en-us/sections/360008413952-Security-Advisories-and-Security-Release-Notes

New features
-------------
- Made retries and delays in health checks configurable for customers 
- Introduced Indexing and default rollover strategy for log42j file

Notable enhancements
-------------
- Added the possiblity to override a list of loggers using the update_log4j task in the common role
- Add apt-key approach was deprecated in ubuntu os. Made the changes to move to a modern approach
- Enhanced security by masking potentially exposed sensitive secrets

Bug fixes
-------------
- Fixes idempotency on config files when using secrets protection feature
- Fixed Connector deployment failures for mtls enabled with provided keystore/trustore in rolling deployments
- Zookeeper based kafka cluster on JBOD can use migration playbook to move to KRaft 

v8.0.2
======

Notable fixes
-------------
- CP critical security and vulnerability fixes can be found at https://support.confluent.io/hc/en-us/sections/360008413952-Security-Advisories-and-Security-Release-Notes

v8.0.1
======

Notable enhancements
-------------
- Added configurations to enable Jolokia Access Control

Notable fixes
-------------
- Removed Confluent Metrics Reporter config from broker and controller
- Prometheus/Alertmanager Health Check fixed for Control Center Next Gen
- Bug Fix to enable Control Center Next Gen systemd service for archive installations
- CP critical security and vulnerability fixes can be found at https://support.confluent.io/hc/en-us/sections/360008413952-Security-Advisories-and-Security-Release-Notes

v8.0.0
======
New features
-------------
- Zookeeper support has been removed. All users must now use the KRaft Controller architecture.
- Legacy Control Center has been deprecated. The Next Gen Control Center is now the default.
- Full IPv6 support is now available across all Confluent Platform components, including Control Center Next Gen.
- log4j1 support is removed — Components have been migrated to log4j2.
- CP Ansible now uses Confluent CLI instead of Confluent Hub Client for managing connectors.
- OAuth client assertion support (i.e. passwordless authentication) is now available across all CP components.
- Cluster migration to RBAC with mTLS is now supported for those currently using LDAP or OAuth authentication.

Notable enhancements
-------------
- Default Confluent CLI version upgraded to v4.26.0.
- Support added for Ansible versions 10 and 11.
- Support added for Java 21.
- Jetty upgraded from version 9 to version 12.
- SNI headers are now required by default.
- Users can now explicitly whitelist IdP endpoints.

Deprecations
-------------
- Confluent Hub Client is now deprecated.
- Java 8 and Java 11 are no longer supported.
- Ansible versions 7 and 8 are no longer supported.
- Python versions earlier than 3.10 are no longer supported.

v7.9.0
======

New features
-------------
- OAuth & OIDC capabilities have been added for Ksqldb as a server and C3 as its client.

Notable enhancements
-------------
- Ubuntu 24.04 Operating system is now supported.
- The JMX exporter version has been upgraded to the latest, 1.0.1, and the deprecated configurations have been removed.

v7.8.0
======

New features
-------------
- Role-based access control (RBAC) with principal from mTLS certs is now supported
- SASL/SCRAM authentication support for kraft controllers and broker communication

Notable enhancements
-------------
- Ubuntu 22, Alma Linux 8, and Alma Linux 9 Operating systems are now supported

v7.7.0
======

New features
-------------
- OAuth & OIDC capabilities added for Confluent Server, C3, SR, Connect and REST Proxy
- Migration of existing clusters from LDAP to LDAP+OAuth is supported

Notable enhancements
-------------

- Amazonlinux 2023 and Debian 12 Operating Systems are now supported
- Ansible Versions 8 and 9 are now supported
- IdP with Self Signed Certs is now supported

v7.6.1
======

Notable enhancements
-------------

- Updated default confluent cli version to 3.55.0

Notable fixes
-------------

- Connect and Ksqldb clusters are correctly registered even for co-located components
- Critical security and vulnerability issues were fixed



v7.6.0
======

New features
-------------

- In place upgrade from Zookeeper to Kraft is now supported
- ARM64 architecture is now supported in production
- Deploying connectors now supported on clusters with RBAC & mTLS

Notable enhancements
-------------

- Rocky Linux 8 and Rocky Linux 9 Operating Systems are now supported
- Discovery has been de-coupled from cp-ansible and is now a present in separate repo named cp-discovery
- Custom port can now be used in Kraft Controller listener

v7.5.2
======

Notable fixes
-------------

- Critical security and vulnerability issues were fixed.


v7.5.1
======

Notable enhancements
-------------

- Updated default confluent cli version to 3.30.1
- Fixed bugs in discovery to generate inventory file with appropriate security protocols
- Ansible builtin File mode is now string instead of octal

v7.5.0
======

New features
-------------

- Configure single sign-on (SSO) authentication for Control Center using OpenID Connect (OIDC)
- Enable FIPS on Confluent Platform(CP) for RHEL8 & RHEL9 using cp-ansible.

Notable enhancements
-------------

- Added capability to discover multiple workers in the connect cluster in discovery
- Added support to specify ansible_password in discovery

v7.4.1
======

Notable enhancements
-------------

- Parametrize the number of retries for MDS API requests
- Add Broker's principals to Controller's super user list on a Kraft cluster with RBAC
- Removed timeout configs from client properties of Kafka Broker, allowing customers to use custom timeout values
- Archived installation of Confluent Platform on Debian 9 since the OS version reached end-of-life


v7.4.0
======

New features
-------------

- CP-ansible supports KRaft-based fresh Confluent Platform deployments
- CP-ansible includes the Confluent Ansible Discovery tool for migrating stand-alone Confluent Platform deployments to Ansible-managed Confluent Platform environments

Notable enhancements
-------------

- Default confluent cli version has been updated to 3.2.1, which removes the dependency of secrets protection on rbac
- Added variable to customize the number of days from Certificate Authority creation to expiration
- Dedicated playbook to validate hosts
- Added support for custom Kerberos client configuration file and custom path
- Switched to archive repo for debian9 since it reached end-of-life
- Added support for RHEL9 OS on CP

Upgrade considerations
-------------

- Upgrades to CP 7.4 can be taken up with CP-Ansible using Ansible versions 4 - 7 (ansible-core versions 2.11 - 2.14)

v7.3.4
======

Notable fixes
-------------

- Introduced timeout while deploying connector
- Added optional vars to configure kerberos.kdc_port (default: 88), kerberos.admin_port (default: 749)
- Minor fixes to support confluent CLI v3
- Fixed minor bugs in SSL principal mapping rule logic
- Fixed some non-root CP deployment issues
- Fixed mTLS healthchecks

v7.3.3
======

Notable enhancements
-------------

- Move out host validations as an on-demand playbook
- Improve error handling deploying kafka connectors
- Add confluent.ssl.* properties
- Fix export certificates logic from Keystore and Truststore
- Fix JMX Exporter Rules
- Support custom kerberos client config file and custom path
- Add retries to register cluster task


v7.3.2
======

Notable enhancements
-------------

- Added provision to configure Kafka Connect Replicator custom rest extension classes
- For archive installations, fixed logic to use `config_prefix` variable for zookeeper, kafka broker, schema registry, kafka connect
- Skip "Install pip" and "Upgrade pip" tasks using `package` tag
- Introduced new tag `cp_package` for installing/ upgrading confluent packages


v7.3.1
======

Notable enhancements
-------------

- Bug fixes to enable running playbook in ansible check mode.
- Validation about python version - 3.6+
- Bug fixes for rhel7 related to epel-release package


v7.3.0
======

New features
-------------

- CP-Ansible playbooks are Red Hat certified now and are available on Automation Hub starting 7.0.X
- Confluent Platform and CP-Ansible now supports JDK 17, in addition to JDK 8 and JDK 11. CP-Ansible support is now available for custom Java installations too.
- Day 2 Operations - upgrade from non-RBAC to RBAC using CP-Ansible is guarded with zero downtime and officially supported.
- Ansible Playbooks for Confluent Platform is now officially supported for Ansible 2.12 and 2.13 in addition to 2.11.

Notable enhancements
-------------

- Default confluent cli version has been updated to 2.28.1 from 2.19
- New var ansible_become_localhost introduced to specify the become value for localhost - used when dealing with any file present on localhost/controller
- Dedicated playbook to restart services manually
- rbac_component_additional_system_admins now supports assignment of principals and not just users
- Pip and python modules can/will now be installed on managed nodes via CP-Ansible

Upgrade considerations
-------------

- Upgrades to CP 7.3 can be taken up with CP-Ansible using Ansible 2.12 and 2.13 too.
- Variable rbac_component_additional_system_admins now can be updated in inventory file for assignment of principals. Backward compatible.


v7.2.1
======

New features
-------------

You can obfuscate sensitive information in Confluent Platform component logs and then create a single bundle of those logs to share with Confluent Support.

Notable enhancements
-------------

You can configure CP-Ansible to use the JKS files existing on each worker node for TLS encryption. You dont need to provide the JKS files on the Ansible control node. For more information, see Configure Encryption for Confluent Platform with Ansible Playbooks.

Upgrade considerations
-------------

CP-Ansible 7.2 does not support Ansible 2.9 or Python 2.x because those runtimes are end-of-life. Upgrade to Ansible 2.11+ or Python 3.6+ to use CP-Ansible 7.2 (https://docs.confluent.io/ansible/7.2.0/ansible-encrypt.html).


v7.1.3
======

New features
-------------

- Ansible Playbooks for Confluent Platform now have tag-based separation of tasks that require root permission from tasks that do not require root permission. You can take advantage of these tags to run tasks that do not require root permission. This enables users who have their own method to manage the prerequisites of Confluent Platform to use the Ansible Playbooks for Confluent Platform without root privileges.
- You can customize the SSL principal name by extracting one of the fields from the long distinguished name.

Notable enhancements
-------------

- Extended the support of the Ansible Playbooks for Confluent Platform to include Ansible 2.9 and Python 2.7.
- Extended host validation for memory and storage validation during installation.

Upgrade considerations
-------------

The Confluent CLI v2 has a breaking change that impacts Confluent Platform upgrades performed using Ansible Playbooks for Confluent Platform. Specifically, if you are using secret protection without RBAC, you cannot upgrade to Confluent Platform 7.1 as RBAC is mandatory with secret protection. For additional details, see here (https://docs.confluent.io/confluent-cli/current/migrate.html#breaking-changes-for-confluent-cli).


v7.0.5
======

Refer https://docs.confluent.io/platform/7.0.5/release-notes/index.html#ansible for more details.

New features
-------------

The Ansible Playbooks for Confluent Platform are now structured as Ansible Collections (https://docs.ansible.com/collections.html). This modernizes the structure of the Ansible Playbooks for Confluent Platform to conform with industry-standard best practices for Ansible. This will make it easier to compose using the Ansible Playbooks for Confluent Platform and other Ansible content, and improve the ability for your organization to provision and configure software holistically and consistently with Ansible. To understand how to work with the new structure, see the documentation on downloading Ansible Playbooks for Confluent Platform and using the Playbooks to install or upgrade Confluent Platform.

Notable enhancements
-------------

- Installs Java version 11 by default; the previous default was Java version 8. If you want to use Java 8, you can use the inventory variable appropriate for your platform: ubuntu_java_package_name, debian_java_package_name, or redhat_java_package_name.
- Adds support for Ubuntu 20.
- Adds support for Debian 10.

Notable fixes
-------------

When debug is enabled with the -vvv Ansible option, sensitive information, such as passwords, certificates, and keys, are printed in the output. Ansible does not provide a way to suppress sensitive information with the -vvv. Therefore, it is not recommended to use the debug mode in production environments.
As an alternative, use the playbook with the --diff option when troubleshooting issues. With this release, Ansible Playbooks for Confluent Platform no longer prints sensitive information, such as passwords, certificates, and keys, in the output of the --diff option.
For details, see Troubleshoot (https://docs.confluent.io/ansible/current/ansible-troubleshooting.html).

Known issues
-------------

If you have deployed Confluent Platform with the Ansible Playbooks where Java 8 was installed, you cannot use Ansible Playbooks to update the Confluent Platform deployment to use Java 11. Even if your inventory file is configured to install Java 11, running the Ansible Playbooks will only install Java 11 but the Confluent Platform components will continue to use Java 8.

Upgrade considerations
-------------

- If you are deploying Confluent Platform with the Ansible Playbooks configured for FIPS operational readiness, you must use Java 8. Confluent Platform FIPS operational readiness is not compatible with Java 11. For new installations or upgrades where FIPS operational readiness is desired, it is recommended that you explicitly configure your inventory file to use Java 8 by using the inventory variable appropriate for your platform: ubuntu_java_package_name, debian_java_package_name, or redhat_java_package_name.
- The Ansible Playbooks are now structured as Ansible Collections. To understand how to work with the new structure, see the documentation on using the Playbooks to upgrade Confluent Platform (https://docs.confluent.io/ansible/current/ansible-upgrade.html).
