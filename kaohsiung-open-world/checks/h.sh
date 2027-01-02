# h.sh port js... : run javascript in the open page | h.sh port -s name : picture | -r reload | -e errors
P=$1; shift; case "$1" in -s) curl -s -m 40 "127.0.0.1:$P/shot?n=$2";; -r) curl -s "127.0.0.1:$P/reload";; -e) curl -s "127.0.0.1:$P/err?c=1";; *) curl -s -m ${M:-60} --data-binary "$1" "127.0.0.1:$P/";; esac
