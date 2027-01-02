import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_mariadb_installed(host):
    assert host.exists('mariadb')


def test_nginx_installed(host):
    pkg = host.package('nginx')

    assert pkg.is_installed


def test_php_installed(host):
    assert host.run('php -v').rc == 0


def test_tools_site_served(host):
    assert host.file('/var/www/tools/index.php').exists
    assert host.file('/etc/nginx/sites-enabled/tools.conf').exists
