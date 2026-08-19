"""Tools wrapping rhos-vaf/dev-tools make targets.

Each tool is a plain `def` returning a status dict (template tools-first convention).
Read/safe tools auto-run; write/destructive tools require confirm=True (plan Sec 3).
"""
from __future__ import annotations

from typing import Any, Dict

from rhoso_accel_mcp.utils.pylogger import get_python_logger
from rhoso_accel_mcp.utils.runner import run_make

logger = get_python_logger()


def _needs_confirm(target: str) -> Dict[str, Any]:
    return {
        "status": "error",
        "message": (
            f"Refusing to run '{target}' without confirm=true. "
            "This target changes real infrastructure; call again with confirm=true."
        ),
        "command": f"make {target}",
        "stdout": "",
        "stderr": "",
        "exit_code": None,
    }


# --------------------------------------------------------------------------- #
# Read / safe targets                                                         #
# --------------------------------------------------------------------------- #

def devtools_show_config() -> Dict[str, Any]:
    """Display the current dev-tools deployment configuration.

    TOOL_NAME=devtools_show_config
    DISPLAY_NAME=Show dev-tools Config
    USECASE=Inspect the effective SNO/RHOSO configuration before deploying.
    INSTRUCTIONS=Call with no arguments.
    INPUT_DESCRIPTION=none
    OUTPUT_DESCRIPTION=status, stdout (config dump), stderr, exit_code
    EXAMPLES=devtools_show_config()
    PREREQUISITES=configs/sno.local.sh present (optional)
    RELATED_TOOLS=devtools_validate_config
    """
    return run_make("show_config")


def devtools_validate_config() -> Dict[str, Any]:
    """Validate the dev-tools configuration before deployment.

    TOOL_NAME=devtools_validate_config
    DISPLAY_NAME=Validate dev-tools Config
    USECASE=Confirm required SNO_* variables and BMC credentials are set.
    INSTRUCTIONS=Call with no arguments; fix any reported missing variables.
    INPUT_DESCRIPTION=none
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_validate_config()
    PREREQUISITES=SNO_BMC_HOST, SNO_NODE_MAC set (via configs/sno.local.sh)
    RELATED_TOOLS=devtools_show_config, devtools_deploy_sno
    """
    return run_make("validate_config")


def devtools_show_kubeconfig() -> Dict[str, Any]:
    """Show the kubeconfig location and access instructions for the SNO cluster.

    TOOL_NAME=devtools_show_kubeconfig
    DISPLAY_NAME=Show Kubeconfig
    USECASE=Find how to reach the cluster after deploy_sno completes.
    INSTRUCTIONS=Call after deploy_sno.
    INPUT_DESCRIPTION=none
    OUTPUT_DESCRIPTION=status, stdout (kubeconfig path/instructions), stderr, exit_code
    EXAMPLES=devtools_show_kubeconfig()
    PREREQUISITES=deploy_sno has run
    RELATED_TOOLS=devtools_deploy_sno
    """
    return run_make("show_kubeconfig")


# --------------------------------------------------------------------------- #
# Write / destructive targets (confirm-guarded)                              #
# --------------------------------------------------------------------------- #

def devtools_deploy_sno(confirm: bool = False) -> Dict[str, Any]:
    """Deploy Single Node OpenShift via dev-tools `make deploy_sno`.

    TOOL_NAME=devtools_deploy_sno
    DISPLAY_NAME=Deploy Single Node OpenShift
    USECASE=Provision the SNO cluster RHOSO installs on. DESTRUCTIVE (bare metal).
    INSTRUCTIONS=1) Ensure configs/sno.local.sh is set. 2) Call with confirm=true.
    INPUT_DESCRIPTION=confirm (bool) — must be true; guards against accidental provisioning
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_deploy_sno(confirm=True)
    PREREQUISITES=Valid BMC creds + configs/sno.local.sh
    RELATED_TOOLS=devtools_validate_config, devtools_show_kubeconfig
    """
    if not confirm:
        return _needs_confirm("deploy_sno")
    return run_make("deploy_sno")


def devtools_install_lvm_operator(confirm: bool = False) -> Dict[str, Any]:
    """Install the LVM Storage Operator on the cluster.

    TOOL_NAME=devtools_install_lvm_operator
    DISPLAY_NAME=Install LVM Storage Operator
    USECASE=Provide local storage for RHOSO. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_install_lvm_operator(confirm=True)
    PREREQUISITES=SNO_OPENSHIFT_VERSION set; cluster reachable
    RELATED_TOOLS=devtools_configure_lvm_cluster
    """
    if not confirm:
        return _needs_confirm("install_lvm_operator")
    return run_make("install_lvm_operator")


def devtools_configure_lvm_cluster(confirm: bool = False) -> Dict[str, Any]:
    """Configure the LVMCluster device class.

    TOOL_NAME=devtools_configure_lvm_cluster
    DISPLAY_NAME=Configure LVMCluster
    USECASE=Register storage devices with the LVM operator. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_configure_lvm_cluster(confirm=True)
    PREREQUISITES=SNO_LVM_DEVICES set; LVM operator installed
    RELATED_TOOLS=devtools_install_lvm_operator
    """
    if not confirm:
        return _needs_confirm("configure_lvm_cluster")
    return run_make("configure_lvm_cluster")


def devtools_install_gitops_operator(confirm: bool = False) -> Dict[str, Any]:
    """Install the OpenShift GitOps (ArgoCD) operator.

    TOOL_NAME=devtools_install_gitops_operator
    DISPLAY_NAME=Install OpenShift GitOps Operator
    USECASE=Install ArgoCD used to deploy RHOSO via GitOps. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_install_gitops_operator(confirm=True)
    PREREQUISITES=cluster reachable
    RELATED_TOOLS=devtools_enable_argocd, devtools_configure_openshift_gitops
    """
    if not confirm:
        return _needs_confirm("install_gitops_operator")
    return run_make("install_gitops_operator")


def devtools_enable_argocd(confirm: bool = False) -> Dict[str, Any]:
    """Enable an ArgoCD instance with OpenStack health checks.

    TOOL_NAME=devtools_enable_argocd
    DISPLAY_NAME=Enable ArgoCD Instance
    USECASE=Stand up the ArgoCD instance. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_enable_argocd(confirm=True)
    PREREQUISITES=GitOps operator installed
    RELATED_TOOLS=devtools_install_gitops_operator, devtools_configure_openshift_gitops
    """
    if not confirm:
        return _needs_confirm("enable_argocd")
    return run_make("enable_argocd")


def devtools_configure_openshift_gitops(confirm: bool = False) -> Dict[str, Any]:
    """Configure ArgoCD with cluster-wide permissions and TLS.

    TOOL_NAME=devtools_configure_openshift_gitops
    DISPLAY_NAME=Configure OpenShift GitOps
    USECASE=Grant ArgoCD the permissions/TLS RHOSO needs. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_configure_openshift_gitops(confirm=True)
    PREREQUISITES=ArgoCD instance enabled
    RELATED_TOOLS=devtools_enable_argocd
    """
    if not confirm:
        return _needs_confirm("configure_openshift_gitops")
    return run_make("configure_openshift_gitops")


def devtools_deploy_openstack_dependencies(confirm: bool = False) -> Dict[str, Any]:
    """Deploy OpenStack dependencies (Cert-manager, MetalLB, NMState).

    TOOL_NAME=devtools_deploy_openstack_dependencies
    DISPLAY_NAME=Deploy OpenStack Dependencies
    USECASE=Install the operators RHOSO depends on. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_deploy_openstack_dependencies(confirm=True)
    PREREQUISITES=cluster reachable
    RELATED_TOOLS=devtools_deploy_openstack_operator
    """
    if not confirm:
        return _needs_confirm("deploy_openstack_dependencies")
    return run_make("deploy_openstack_dependencies")


def devtools_deploy_openstack_operator(confirm: bool = False) -> Dict[str, Any]:
    """Deploy the OpenStack operator.

    TOOL_NAME=devtools_deploy_openstack_operator
    DISPLAY_NAME=Deploy OpenStack Operator
    USECASE=Install the RHOSO OpenStack operator. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_deploy_openstack_operator(confirm=True)
    PREREQUISITES=OpenStack dependencies deployed
    RELATED_TOOLS=devtools_deploy_openstack_operator_cr
    """
    if not confirm:
        return _needs_confirm("deploy_openstack_operator")
    return run_make("deploy_openstack_operator")


def devtools_deploy_openstack_operator_cr(confirm: bool = False) -> Dict[str, Any]:
    """Deploy the OpenStack operator CR to bootstrap services.

    TOOL_NAME=devtools_deploy_openstack_operator_cr
    DISPLAY_NAME=Deploy OpenStack Operator CR
    USECASE=Bootstrap the RHOSO services via the operator CR. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_deploy_openstack_operator_cr(confirm=True)
    PREREQUISITES=OpenStack operator deployed
    RELATED_TOOLS=devtools_deploy_openstack_operator
    """
    if not confirm:
        return _needs_confirm("deploy_openstack_operator_cr")
    return run_make("deploy_openstack_operator_cr")


def devtools_deploy_eso_secrets_operator(confirm: bool = False) -> Dict[str, Any]:
    """Deploy the External Secrets Operator (recommended secrets backend).

    TOOL_NAME=devtools_deploy_eso_secrets_operator
    DISPLAY_NAME=Deploy External Secrets Operator
    USECASE=Install ESO to sync secrets from Vault. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_deploy_eso_secrets_operator(confirm=True)
    PREREQUISITES=cluster reachable
    RELATED_TOOLS=devtools_configure_eso_authentication
    """
    if not confirm:
        return _needs_confirm("deploy_eso_secrets_operator")
    return run_make("deploy_eso_secrets_operator")


def devtools_deploy_vault_secrets_operator(confirm: bool = False) -> Dict[str, Any]:
    """Deploy the Vault Secrets Operator.

    TOOL_NAME=devtools_deploy_vault_secrets_operator
    DISPLAY_NAME=Deploy Vault Secrets Operator
    USECASE=Install the Vault Secrets Operator. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_deploy_vault_secrets_operator(confirm=True)
    PREREQUISITES=cluster reachable
    RELATED_TOOLS=devtools_configure_vault_authentication
    """
    if not confirm:
        return _needs_confirm("deploy_vault_secrets_operator")
    return run_make("deploy_vault_secrets_operator")


def devtools_configure_eso_authentication(confirm: bool = False) -> Dict[str, Any]:
    """Configure the ESO SecretStore with Vault AppRole authentication (recommended).

    TOOL_NAME=devtools_configure_eso_authentication
    DISPLAY_NAME=Configure ESO Authentication
    USECASE=Wire ESO to Vault via AppRole. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_configure_eso_authentication(confirm=True)
    PREREQUISITES=OPENSTACK_NAMESPACE set; ESO deployed
    RELATED_TOOLS=devtools_deploy_eso_secrets_operator
    """
    if not confirm:
        return _needs_confirm("configure_eso_authentication")
    return run_make("configure_eso_authentication")


def devtools_configure_vault_authentication(confirm: bool = False) -> Dict[str, Any]:
    """Configure Vault AppRole authentication.

    TOOL_NAME=devtools_configure_vault_authentication
    DISPLAY_NAME=Configure Vault Authentication
    USECASE=Set up Vault AppRole auth for the deployment. Modifies the cluster.
    INPUT_DESCRIPTION=confirm (bool) — must be true
    OUTPUT_DESCRIPTION=status, stdout, stderr, exit_code
    EXAMPLES=devtools_configure_vault_authentication(confirm=True)
    PREREQUISITES=OPENSTACK_NAMESPACE set; Vault Secrets Operator deployed
    RELATED_TOOLS=devtools_deploy_vault_secrets_operator
    """
    if not confirm:
        return _needs_confirm("configure_vault_authentication")
    return run_make("configure_vault_authentication")


# All tool callables, in a sensible deploy order, for central registration.
ALL_TOOLS = [
    devtools_show_config,
    devtools_validate_config,
    devtools_show_kubeconfig,
    devtools_deploy_sno,
    devtools_install_lvm_operator,
    devtools_configure_lvm_cluster,
    devtools_install_gitops_operator,
    devtools_enable_argocd,
    devtools_configure_openshift_gitops,
    devtools_deploy_openstack_dependencies,
    devtools_deploy_openstack_operator,
    devtools_deploy_openstack_operator_cr,
    devtools_deploy_eso_secrets_operator,
    devtools_deploy_vault_secrets_operator,
    devtools_configure_eso_authentication,
    devtools_configure_vault_authentication,
]
