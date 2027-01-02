sa_lamp_dev
===========

[![Build Status](https://github.com/softasap/sa_lamp_dev/workflows/CI/badge.svg?event=push)](https://github.com/softasap/sa_lamp_dev/actions?query=workflow%3ACI)

Development tools layer over a unix dev box (targeting vagrant, generally).
The role does not install the stack itself - it expects nginx, PHP-FPM and
MariaDB to be provided by the companion softasap roles (`sa-nginx`,
`sa-php-fpm`, `sa-mariadb`) and wires on top of them:

- [PimpMyLog](https://github.com/potsky/PimpMyLog) log viewer under `/pimpmylog/`
  (installed and served through the tools pool; note: upstream PimpMyLog is
  dormant and calls `get_magic_quotes_gpc()`, removed in PHP 8.0 - the app
  itself returns HTTP 500 on every modern PHP until upstream resumes or a
  maintained fork is adopted)
- [Adminer](https://www.adminer.org/) DB admin UI under `/adminer/`
- a dashboard page under `/` (with links to the tools) and a `phpinfo()` page under `/info.php`
- a dedicated PHP-FPM pool (`dashboard`) running under the deployer user, so
  the tools can read logs and write their own configuration
- an nginx vhost (`sites-enabled/tools.conf`) serving the tools site on
  port 80 (default server), including the historical `/pgweb/` and
  `/mailhog/` proxy locations for when those auxiliary services are present

The PHP-FPM layout is distro-tracked: the role auto-detects the installed
PHP version (8.x, varies per platform - observed spread 8.3/8.4/8.0/8.2
across ubuntu2404/debian13/rocky9/alpine319) and derives the pool
directory, service name and socket path per family
(Debian/RedHat/Alpine). Legacy behavior note: the role used to hardcode
`lamp_dev_tools_php_family: 7.2`; the family selector variable is kept
(`default` = auto-detect, or pin e.g. `8.4`).

Example of usage:

Simple

```YAML

     - {
         role: "sa_lamp_dev"
       }


```

Advanced (full LEMP dev box composition)

```YAML
roles:
    - {
        role: "sa-mariadb"
      }
    - {
        role: "sa-php-fpm",
        php_family: default
      }
    - {
        role: "sa-nginx",
        nginx_groups: ["www-data"]
      }
    -  {

         role: "sa_lamp_dev"
       }


```

Role variables
--------------

| variable | default | meaning |
|----------|---------|---------|
| `deployer_user` | `{{ ansible_user_id }}` | owner of the tool files |
| `dashboard_php_pool_user` | `{{ ansible_user_id }}` | unix user the dashboard FPM pool runs as |
| `lamp_dev_tools_base_dir` | `/var/www/tools` | tools site document root |
| `lamp_dev_tools_php_family` | `default` | PHP family selector; `default` auto-detects the distro PHP |
| `dashboard_web_user` | `nginx` | web server user/group (nginx.org builds); set `www-data` for distro nginx |
| `pimpmylog_dir` | `{{ lamp_dev_tools_base_dir }}/pimpmylog` | PimpMyLog install directory |
| `pimpmylog_version` | `master` | PimpMyLog git ref to clone |
| `pimpmylog_unsecure` | `true` | dev-box permissive mode: directory made world-writable so the web process can persist config. Permissive by design for development boxes - do not use on production. |
| `adminer_dir` | `{{ lamp_dev_tools_base_dir }}/adminer` | Adminer install directory |

Usage with ansible galaxy workflow
----------------------------------

If you installed the `sa_lamp_dev` role using the command


`
   ansible-galaxy install softasap.sa_lamp_dev
`

the role will be available in the configured folder
Please adjust the path accordingly.

```YAML

     - {
         role: "softasap.sa_lamp_dev"
       }

```


Development / testing
---------------------

The repo ships a molecule test suite (Poetry-based):

- `make molecule-libvirt` - full default scenario over the
  ubuntu2404 / debian13 / rocky9 / alpine319 VM matrix. The scenario
  composes the sibling roles `sa-mariadb`, `sa-php-fpm` (Debian-family
  platforms; RedHat/Alpine get the direct distro php-fpm install) and
  `sa-nginx` via local scenario-role symlinks before applying the role,
  and the verify step proves the full stack end-to-end: a PHP page served
  by the role's vhost + pool queries MariaDB and renders a control value,
  survives an nginx + php-fpm + mariadb restart, and the dashboard /
  phpinfo / adminer / pimpmylog pages render.
- `make molecule-docker` - CI-friendly scenario on
  geerlingguy ubuntu2404 + ubuntu2604 systemd containers (safe cgroup-v2
  recipe); the same GOLD round-trip runs in-container.
- `make molecule-libvirt-converge` - iterate converge only.

Migration notes (boilerplate upgrade 2026-12-31)
------------------------------------------------

Dropped legacy scaffolding, replaced by the current boilerplate:

- `.travis.yml` and the 20 legacy `tests/Dockerfile.*` + `tests/setup*` +
  `tests/initctl_faker` + `tests/inventory` - replaced by the molecule
  docker scenario and CI workflows.
- legacy molecule files (VirtualBox/vagrant bionic matrix,
  `playbook.yml` with hardcoded `roles: [sa_lamp_dev]`, empty
  `playbook_vars.yml`, `yaml-lint.yml`, `requirements-dev.txt`,
  galaxy-roles `requirements.yml`) - replaced by the current molecule
  layout with `include_role` + `role_under_test` and local scenario-role
  symlinks for the sibling roles.
- `box-example/init.sh` + `.projmodules` (dead submodule initializer);
  `box-example/bootstrap*.sh` modernized to Python 3, `provision_box.sh`
  rewritten env-driven (prudentia and hardcoded credentials removed),
  `box.yml` converted to FQCN and the LEMP composition above.
- The scenario prepare no longer composes `sa-postgres`, `sa-dev-pgweb`
  and `sa-mailhog` (auxiliary dashboard links, not role dependencies);
  the `/pgweb/` and `/mailhog/` vhost locations are kept for when those
  services are present.

Copyright and license
---------------------

Code is dual licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) and the [MIT License] (http://opensource.org/licenses/MIT). Choose the one that suits you best.

Reach us:

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)

Join gitter discussion channel at [Gitter](https://gitter.im/softasap)

Discover other roles at  http://www.softasap.com/roles/registry_generated.html

visit our blog at http://www.softasap.com/blog/archive.html
