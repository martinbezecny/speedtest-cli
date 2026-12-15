speedtest-cli
=============

Measure download speed, upload speed and relative latency from a terminal.
This is the `martinbezecny fork <https://github.com/martinbezecny/speedtest-cli>`_
of Matt Martz's archived `speedtest-cli <https://github.com/sivel/speedtest-cli>`_.
See the `changelog <CHANGELOG.md>`_ for changes in 2.2.0.

Run from source
---------------

The script uses the Python standard library. On Arch Linux, install
``python`` and ``git`` with pacman if needed. Clone the fork and run it
directly to avoid conflicts with an existing system installation::

    git clone https://github.com/martinbezecny/speedtest-cli.git
    cd speedtest-cli
    python3 speedtest.py --version
    python3 speedtest.py --secure --list

For the specific 2.2.0 release, check out the tag with
``git switch --detach v2.2.0`` in the clone.

Install the commands
--------------------

From the repository root, install the checkout in a virtual environment::

    python3 -m venv .venv
    .venv/bin/python -m pip install .
    .venv/bin/speedtest-cli --version

The environment contains both ``speedtest-cli`` and ``speedtest``.
The original PyPI package has the same name. Installing from this
checkout selects the fork.

Run a test
----------

A bandwidth test can consume significant data. List nearby servers first,
run a basic test, or request machine-readable output::

    python3 speedtest.py --secure --list
    python3 speedtest.py --secure --simple
    python3 speedtest.py --secure --json

Use ``--server ID`` to select a listed server, ``--exclude ID`` to skip one,
and ``--single`` to test one connection at a time. Use ``--no-upload`` or
``--no-download`` to skip one direction. For all options, run
``python3 speedtest.py --help``.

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
