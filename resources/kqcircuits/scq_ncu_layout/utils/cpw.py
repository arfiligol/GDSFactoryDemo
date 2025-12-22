from math import pi, sqrt, log, tanh
from scipy.special import ellipk
from scipy.constants import c


def epsilon_eff_cpw(w: float, s: float, h: float, eps_r: float) -> float:
    """
    Compute the effective relative permittivity (ε_eff) for a coplanar waveguide (CPW).

    Parameters
    ----------
    w : float
        Width of the center conductor [m].
    s : float
        Gap between the center conductor and each ground plane [m].
    h : float
        Substrate thickness [m].
    eps_r : float
        Relative permittivity of the substrate [unitless].

    Returns
    -------
    float
        Effective relative permittivity (ε_eff) [unitless].
    """
    # Calculate geometry ratio k = w / (w + 2s)
    k: float = w / (w + 2 * s)
    # Intermediate term for the empirical formula
    term: float = 1.785 * log(h / s) + 1.75
    # Empirical formula for ε_eff, valid for h/s ≥ 1
    eps_eff: float = (
        0.5
        * (eps_r + 1)
        * (
            tanh(term)
            + (k * s / h) * (0.04 - 0.7 * k + 0.01 * (1 - 0.1 * eps_r) * (0.25 + k))
        )
    )
    return eps_eff


def Z0_cpw(w: float, s: float, h: float, eps_r: float) -> float:
    """
    Compute the characteristic impedance (Z0) of a coplanar waveguide (CPW).

    Parameters
    ----------
    w : float
        Width of the center conductor [m].
    s : float
        Gap between the center conductor and each ground plane [m].
    h : float
        Substrate thickness [m].
    eps_r : float
        Relative permittivity of the substrate [unitless].

    Returns
    -------
    float
        Characteristic impedance (Z0) [Ω].
    """
    eps_eff = epsilon_eff_cpw(w, s, h, eps_r)
    # Geometry ratio k = w / (w + 2s)
    k: float = w / (w + 2 * s)
    # Compute the complete elliptic integrals K(k) and K'(k) where m=k^2
    K_k = ellipk(k * k)
    K_kp = ellipk(1 - k * k)
    # Calculate Z0 using the standard CPW formula
    Z0: float = 30 * pi / sqrt(eps_eff) * (K_kp / K_k)
    return Z0


def vp_cpw(w: float, s: float, h: float, eps_r: float) -> float:
    """
    Compute the phase velocity (v_p) of a wave in a coplanar waveguide (CPW).

    Parameters
    ----------
    w : float
        Width of the center conductor [m].
    s : float
        Gap between the center conductor and each ground plane [m].
    h : float
        Substrate thickness [m].
    eps_r : float
        Relative permittivity of the substrate [unitless].

    Returns
    -------
    float
        Phase velocity (v_p) [m/s].
    """
    eps_eff = epsilon_eff_cpw(w, s, h, eps_r)
    v_p: float = c / sqrt(eps_eff)
    return v_p


def omega0_cpw_quarter_wave(
    w: float, s: float, h: float, eps_r: float, length: float
) -> float:
    """
    Compute the resonant angular frequency (ω0) of a λ/4 CPW resonator.

    Parameters
    ----------
    w : float
        Width of the center conductor [m].
    s : float
        Gap between the center conductor and each ground plane [m].
    h : float
        Substrate thickness [m].
    eps_r : float
        Relative permittivity of the substrate [unitless].
    length : float
        Physical length of the λ/4 resonator [m].

    Returns
    -------
    float
        Resonant angular frequency (ω0) [rad/s].
    """
    v_p = vp_cpw(w, s, h, eps_r)
    # For a quarter-wave resonator: l = λ/4 => λ = 4l => f0 = v_p / λ
    f0: float = v_p / (4 * length)
    omega0: float = 2 * pi * f0
    return omega0


def omega0_cpw_half_wave(
    w: float, s: float, h: float, eps_r: float, length: float
) -> float:
    """
    Compute the resonant angular frequency (ω0) of a λ/2 CPW resonator.

    Parameters
    ----------
    w : float
        Width of the center conductor [m].
    s : float
        Gap between the center conductor and each ground plane [m].
    h : float
        Substrate thickness [m].
    eps_r : float
        Relative permittivity of the substrate [unitless].
    length : float
        Physical length of the λ/2 resonator [m].

    Returns
    -------
    float
        Resonant angular frequency (ω0) [rad/s].
    """
    v_p = vp_cpw(w, s, h, eps_r)
    # For a half-wave resonator: l = λ/2 => λ = 2l => f0 = v_p / λ
    f0: float = v_p / (2 * length)
    omega0: float = 2 * pi * f0
    return omega0


# Example usage
if __name__ == "__main__":
    w_ex = 10e-6  # 10 μm
    s_ex = 6e-6  # 6 μm
    h_ex = 500e-6  # 500 μm
    eps_r_ex = 11.9  # Relative permittivity of Si
    l_ex = 12000e-6  # 5 mm resonator length
    print(
        f"Effective permittivity ε_eff = {epsilon_eff_cpw(w_ex, s_ex, h_ex, eps_r_ex):.4f}"
    )
    print(f"Characteristic impedance Z0 = {Z0_cpw(w_ex, s_ex, h_ex, eps_r_ex):.2f} Ω")
    print(f"Phase velocity v_p = {vp_cpw(w_ex, s_ex, h_ex, eps_r_ex):.2e} m/s")
    print(
        f"Resonant ω0 = {omega0_cpw_quarter_wave(w_ex, s_ex, h_ex, eps_r_ex, l_ex):.2e} rad/s"
    )
