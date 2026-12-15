speedtest-cli
=============

Measure download speed, upload speed and relative latency from a terminal.
This is the `martinbezecny fork <https://github.com/martinbezecny/speedtest-cli>`_
of Matt Martz's archived `speedtest-cli <https://github.com/sivel/speedtest-cli>`_.
See the `changelog <CHANGELOG.md>`_ for changes in 2.2.0.

Installation
------------

You need Git and ``uv``, a tool that installs Python applications in
isolated environments. If ``uv --version`` already works, skip to the
speedtest installation below.

On Linux or macOS, install ``uv`` with Astral's installer::

    curl -LsSf https://astral.sh/uv/install.sh | sh

On Windows, run this command in PowerShell::

    winget install --id=astral-sh.uv -e

Open a new terminal and run ``uv --version`` to verify the installation.
For other options, see the
`official uv installation guide <https://docs.astral.sh/uv/getting-started/installation/>`_.

Install speedtest from the fork's ``master`` branch for your user account::

    uv tool install git+https://github.com/martinbezecny/speedtest-cli.git

If you already have this repository checked out, run ``uv tool install .``
from its root instead. If uv reports that the tools directory is missing
from your PATH, run ``uv tool update-shell`` and open a new terminal.

Usage
-----

From any directory, run a full download and upload test with::

    speedtest

A full test can use significant data. To list nearby servers without
running a bandwidth test, use ``speedtest --secure --list``. For a short
summary or JSON output, run one of these commands::

    speedtest --secure --simple
    speedtest --secure --json

Use ``--server ID`` to select a listed server, ``--exclude ID`` to skip one,
and ``--single`` to test one connection at a time. Use ``--no-upload`` or
``--no-download`` to skip one direction. For all options, run
``speedtest --help``.

The ``--secure`` flag selects HTTPS for configuration, directory and
result submission requests. Individual test servers can advertise HTTP
URLs. Only use ``--share`` if you want to submit results for a share link.
Review output for your public IP address before posting logs or results.

Interpreting results
--------------------

The client tries another directory if the nearest automatic candidate
is more than 100 km away. It keeps the closest available list if all
directories return distant servers. Selection favors servers with more
successful probes, then compares their mean latency.

For compatibility, the displayed ping is half the mean time to receive
HTTP response headers for successful probes. It is an estimate used to
compare servers and can differ from ICMP ping. Upload accounting excludes
failed or interrupted requests and caps bytes at the server's reported
size when available. This can undercount partial transfers.

JSON and CSV report speeds in bits per second. A requested test with no
measurable data exits with an error. Scripts should check the exit status
before parsing the output.

Python API
----------

From the checkout or an environment containing this fork, list the closest
servers without running a bandwidth test::

    import speedtest

    client = speedtest.Speedtest(secure=True)
    for server in client.get_closest_servers():
        print(server['id'], server['name'], server['country'])

Tests and support
-----------------

Run the regression suite with Python 3.10 through 3.14::

    python3 -W error -m unittest discover -s tests -v

Tests use simulated responses and a temporary HTTP server on 127.0.0.1.
They do not contact Speedtest.net. See `CONTRIBUTING.md <CONTRIBUTING.md>`_
or `report an issue <https://github.com/martinbezecny/speedtest-cli/issues>`_.

Distributed under the `Apache License 2.0 <LICENSE>`_.
