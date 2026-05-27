from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
from django.utils.timezone import now


# =============================================================
# STYLES GLOBAUX
# =============================================================
def get_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='Titre',
        fontSize=16,
        fontName='Helvetica-Bold',
        alignment=TA_CENTER,
        spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name='SousTitre',
        fontSize=11,
        fontName='Helvetica',
        alignment=TA_CENTER,
        spaceAfter=12,
        textColor=colors.grey
    ))
    styles.add(ParagraphStyle(
        name='Label',
        fontSize=10,
        fontName='Helvetica-Bold',
        spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name='Valeur',
        fontSize=10,
        fontName='Helvetica',
        spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name='PiedPage',
        fontSize=8,
        fontName='Helvetica',
        alignment=TA_CENTER,
        textColor=colors.grey
    ))
    return styles


# =============================================================
# FICHE ÉLÈVE
# =============================================================
def generer_fiche_eleve(eleve):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )
    styles = get_styles()
    elements = []

    # En-tête
    elements.append(Paragraph("FICHE ÉLÈVE", styles['Titre']))
    elements.append(Paragraph(
        "Système de Suivi Scolaire",
        styles['SousTitre']
    ))
    elements.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor('#2563EB')
    ))
    elements.append(Spacer(1, 0.5*cm))

    # Informations personnelles
    elements.append(
        Paragraph("INFORMATIONS PERSONNELLES", styles['Label'])
    )
    elements.append(Spacer(1, 0.2*cm))

    data = [
        ['N° Identification', eleve.numero_identification],
        ['Nom complet', f"{eleve.nom} {eleve.prenom}"],
        ['Sexe', eleve.get_sexe_display()],
        ['Date de naissance',
         eleve.date_naissance.strftime('%d/%m/%Y')],
        ['Lieu de naissance', eleve.lieu_naissance],
        ['Statut dossier', eleve.get_statut_dossier_display()],
    ]

    table = Table(data, colWidths=[5*cm, 12*cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1),
         colors.HexColor('#EFF6FF')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1),
         [colors.white, colors.HexColor('#F8FAFC')]),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 0.5*cm))

    # Parents / tuteurs
    if eleve.parents.exists():
        elements.append(
            Paragraph("PARENTS / TUTEURS", styles['Label'])
        )
        elements.append(Spacer(1, 0.2*cm))

        parent_data = [['Nom', 'Lien', 'Téléphone']]
        for parent in eleve.parents.all():
            parent_data.append([
                f"{parent.nom} {parent.prenom}",
                parent.get_lien_parente_display(),
                parent.telephone
            ])

        parent_table = Table(
            parent_data,
            colWidths=[7*cm, 4*cm, 6*cm]
        )
        parent_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0),
             colors.HexColor('#2563EB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1),
             [colors.white, colors.HexColor('#F8FAFC')]),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(parent_table)

    elements.append(Spacer(1, 1*cm))

    # Pied de page
    elements.append(HRFlowable(
        width="100%", thickness=0.5,
        color=colors.lightgrey
    ))
    elements.append(Spacer(1, 0.2*cm))
    elements.append(Paragraph(
        f"Document généré le "
        f"{now().strftime('%d/%m/%Y à %H:%M')}",
        styles['PiedPage']
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer


# =============================================================
# RELEVÉ ANNUEL
# =============================================================
def generer_releve_annuel(suivi):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )
    styles = get_styles()
    elements = []

    # En-tête
    elements.append(
        Paragraph("RELEVÉ ANNUEL", styles['Titre'])
    )
    elements.append(Paragraph(
        f"Année scolaire : {suivi.annee_scolaire.libelle}",
        styles['SousTitre']
    ))
    elements.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor('#2563EB')
    ))
    elements.append(Spacer(1, 0.5*cm))

    # Infos élève
    eleve = suivi.eleve
    data_eleve = [
        ['Élève', f"{eleve.nom} {eleve.prenom}"],
        ['N° Identification', eleve.numero_identification],
        ['École', suivi.ecole.nom],
        ['Classe', suivi.classe.nom],
        ['Niveau', suivi.classe.niveau.nom],
    ]
    table_eleve = Table(data_eleve, colWidths=[5*cm, 12*cm])
    table_eleve.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1),
         colors.HexColor('#EFF6FF')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(table_eleve)
    elements.append(Spacer(1, 0.5*cm))

    # Résultats
    elements.append(
        Paragraph("RÉSULTATS", styles['Label'])
    )
    elements.append(Spacer(1, 0.2*cm))

    moyenne = (
        str(suivi.moyenne_annuelle)
        if suivi.moyenne_annuelle else "Non renseignée"
    )
    decision = suivi.get_decision_display()

    # Couleur selon décision
    couleur_decision = colors.HexColor('#16A34A')
    if suivi.decision == 'redoublant':
        couleur_decision = colors.HexColor('#DC2626')
    elif suivi.decision == 'en_attente':
        couleur_decision = colors.HexColor('#D97706')

    data_resultats = [
        ['Moyenne annuelle', moyenne],
        ['Décision', decision],
        ['Observations', suivi.observations or 'Néant'],
        ['Validé par',
         str(suivi.valide_par) if suivi.valide_par else 'En attente'],
    ]

    table_resultats = Table(
        data_resultats, colWidths=[5*cm, 12*cm]
    )
    table_resultats.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1),
         colors.HexColor('#EFF6FF')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1),
         [colors.white, colors.HexColor('#F8FAFC')]),
    ]))
    elements.append(table_resultats)
    elements.append(Spacer(1, 1*cm))

    # Validation
    if suivi.est_valide:
        elements.append(Paragraph(
            "✓ Document validé administrativement",
            ParagraphStyle(
                'Valide',
                fontSize=10,
                textColor=colors.HexColor('#16A34A'),
                fontName='Helvetica-Bold'
            )
        ))

    elements.append(Spacer(1, 1*cm))
    elements.append(HRFlowable(
        width="100%", thickness=0.5,
        color=colors.lightgrey
    ))
    elements.append(Paragraph(
        f"Document généré le "
        f"{now().strftime('%d/%m/%Y à %H:%M')}",
        styles['PiedPage']
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer


# =============================================================
# HISTORIQUE SCOLAIRE COMPLET
# =============================================================
def generer_historique_scolaire(eleve, suivis):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )
    styles = get_styles()
    elements = []

    elements.append(
        Paragraph("HISTORIQUE SCOLAIRE", styles['Titre'])
    )
    elements.append(Paragraph(
        f"{eleve.nom} {eleve.prenom} "
        f"— {eleve.numero_identification}",
        styles['SousTitre']
    ))
    elements.append(HRFlowable(
        width="100%", thickness=1,
        color=colors.HexColor('#2563EB')
    ))
    elements.append(Spacer(1, 0.5*cm))

    if not suivis:
        elements.append(Paragraph(
            "Aucun historique disponible.",
            styles['Valeur']
        ))
    else:
        data = [['Année', 'École', 'Classe',
                 'Moyenne', 'Décision']]
        for s in suivis:
            data.append([
                s.annee_scolaire.libelle,
                s.ecole.nom,
                s.classe.nom,
                str(s.moyenne_annuelle or '—'),
                s.get_decision_display()
            ])

        table = Table(
            data,
            colWidths=[3*cm, 5*cm, 3*cm, 3*cm, 3*cm]
        )
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0),
             colors.HexColor('#2563EB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1),
             [colors.white, colors.HexColor('#F8FAFC')]),
            ('ALIGN', (3, 0), (3, -1), 'CENTER'),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(table)

    elements.append(Spacer(1, 1*cm))
    elements.append(HRFlowable(
        width="100%", thickness=0.5,
        color=colors.lightgrey
    ))
    elements.append(Paragraph(
        f"Document généré le "
        f"{now().strftime('%d/%m/%Y à %H:%M')}",
        styles['PiedPage']
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer